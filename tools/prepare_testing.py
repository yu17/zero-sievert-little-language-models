"""Install the verified Workshop build locally, back up slot 2, then copy it to slot 3.

Run with ZERO Sievert closed. Never uploads or edits Steam's cloud cache.
"""
import argparse
from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import workshop as ws
from workshop import require

STEAM = Path.home()/'Library/Application Support/Steam'
GAME = '1782120'
SOURCE, TARGET = 'save_shared_2.dat', 'save_shared_3.dat'


def check_closed():
    commands = subprocess.check_output(['/bin/ps', '-A', '-o', 'comm='], text=True)
    require(not any('sievert' in line.lower() for line in commands.splitlines()),
            'Save and quit ZERO Sievert before replacing its mod or test slot.')


def locations(steam):
    library = steam/'steamapps'
    live = library/'common/ZERO Sievert/Mods'/ws.MOD
    local = library/'compatdata'/GAME/'pfx/drive_c/users/steamuser/AppData/Local/ZERO_Sievert'
    user = (local/'last_steam_user.txt').read_text().strip()
    require(user.isdecimal(), 'Cannot identify the active ZERO Sievert profile.')
    return live, local/user


def read_slots(profile):
    source, target = profile/SOURCE, profile/TARGET
    require(not profile.is_symlink() and not source.is_symlink() and not target.is_symlink(),
            'Unexpected link in save paths.')
    data = source.read_bytes()
    saved = json.loads(data)
    require(saved.get('format') == 'json' and saved.get('data', {}).get('general'),
            'Slot 2 does not contain a usable save.')
    previous = target.read_bytes() if target.exists() else None
    require(previous is None or not source.samefile(target), 'The save slots share a file.')
    return data, previous


def write_checked(path, data):
    with path.open('xb') as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    require(path.read_bytes() == data, f'Could not verify {path.name}.')


def refresh_slots(profile, backup_root, slots):
    require(read_slots(profile) == slots, 'Saves changed during installation.')
    source, previous = slots
    backup_root.mkdir(mode=0o700, parents=True, exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix=datetime.now().strftime('before-test-%Y%m%d-%H%M%S-'),
                                   dir=backup_root))
    checksums = []
    for name, data in [(SOURCE, source), (TARGET, previous)]:
        if data is not None:
            write_checked(backup/name, data)
            checksums.append(f'{sha256(data).hexdigest()}  {name}\n')
    write_checked(backup/'SHA256SUMS', ''.join(checksums).encode())
    print('Save backup:', backup)
    target = profile/TARGET
    with tempfile.TemporaryDirectory(dir=profile, prefix='.llm-slot-') as scratch:
        staged = Path(scratch)/TARGET
        write_checked(staged, (backup/SOURCE).read_bytes())
        check_closed()
        require(read_slots(profile) == slots, 'Saves changed. Slot 3 left untouched.')
        os.replace(staged, target)
        try:
            require(read_slots(profile) == (source, source), 'Save verification failed.')
        except BaseException:
            if previous is None:
                target.rename(staged)
            else:
                write_checked(staged, previous)
                os.replace(staged, target)
            raise
    print('Slot 3 is a verified independent copy of slot 2.')
    return backup


def install(live, profile, backup_root):
    check_closed()
    slots = read_slots(profile)
    require(not live.parent.is_symlink() and not any(p.is_symlink() for p in live.rglob('*')),
            'Unexpected link in Mods.')
    previous = ws.read_owner(live)
    _, files = ws.payload(previous[1])
    # Stage outside Mods on the same volume. Keep the previous folder for rollback
    # only until the installed payload and the slot refresh both verify.
    scratch = Path(tempfile.mkdtemp(prefix='.llm-stage-', dir=live.parent.parent))
    candidate = scratch/ws.MOD
    prior = scratch/'previous'
    success = False
    try:
        for name, data in files.items():
            path = scratch/name
            require(candidate in path.parents and '..' not in path.parts, 'Invalid package path.')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        ws.check(candidate)
        require(ws.read_owner(live) == previous, 'Installed metadata changed.')
        check_closed()
        live.rename(prior)
        try:
            candidate.rename(live)
            ws.check(live)
            check_closed()
            backup = refresh_slots(profile, backup_root, slots)
            success = True
            return backup
        except BaseException:
            if not candidate.exists() and live.exists():
                live.rename(candidate)
            if live.exists():
                raise RuntimeError(f'Unexpected mod appeared. Previous installation retained in {prior}')
            prior.rename(live)
            raise
    finally:
        if success or not prior.exists():
            shutil.rmtree(scratch)
        else:
            print('Recovery folder:', scratch, file=sys.stderr)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--steam', type=Path, default=STEAM, help='Steam root containing steamapps')
    args = parser.parse_args()
    try:
        check_closed()
        subprocess.run([sys.executable, str(ws.ROOT/'tools/verify.py')], check=True)
        install(*locations(args.steam), ws.ROOT/'private-saves')
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'STOP. {exc}\n')
    print(f'{ws.TITLE} {ws.VERSION} is installed locally. Use Load Game → slot 3. No upload performed.')
