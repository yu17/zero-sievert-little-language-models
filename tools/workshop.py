"""Stage or check a local ZERO Sievert Workshop update. Never install or upload."""
import argparse
import configparser
import json
import os
from pathlib import Path
import re
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
IDENTITY = json.loads((ROOT / 'content/identity.json').read_text())
MOD = IDENTITY['folder']  # directory key used by existing saves
TITLE = IDENTITY['name']
ITEM = '3860904958'
VERSION = (ROOT / 'VERSION').read_text().strip()
PRIVATE = ROOT / 'workshop'
REFERENCE = PRIVATE / 'owner-meta.ini'
PACKAGE = ROOT / 'dist' / f"{TITLE.replace(' ', '-')}-growth-{VERSION}.zip"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def metadata(raw, owner=True):
    ini = configparser.ConfigParser(interpolation=None, strict=True)
    ini.read_string(raw.decode('utf-8-sig'))
    require(not ini.defaults() and ini.sections() == (['mod', 'leave blank'] if owner else ['mod']),
            'Expected the original game metadata sections.' if owner else 'Unexpected manual ZIP sections.')
    def fields(section):
        return {k: v[1:-1] if v.startswith('"') and v.endswith('"') else v
                for k, v in ini[section].items()}
    mod = fields('mod')
    # Accept the first release as the source of ownership, never as a new payload.
    allowed = {TITLE, MOD} if owner else {TITLE}
    require(mod.get('name') in allowed and mod.get('id') == IDENTITY['id'] == 'fishy.bunkercompanions'
            and mod.get('author') == 'fishy', 'Wrong mod identity.')
    require(not {'workshop_id', 'author_id'}.intersection(mod), 'IDs belong under [leave blank].')
    if not owner:
        return mod, None
    ids = fields('leave blank')
    require(set(ids) == {'workshop_id', 'author_id'} and ids['workshop_id'] == ITEM,
            f'Expected Workshop item {ITEM} and its author ID.')
    require(re.fullmatch(r'[1-9][0-9]*(?:\.0+)?', ids['author_id']), 'Invalid author ID.')
    return mod, ids


def read_owner(folder):
    require(folder.name == MOD and not folder.is_symlink(), 'Select the local Bunker Companions folder.')
    require(not (folder/'meta.ini').is_symlink(), 'Unexpected linked metadata.')
    _, pinned = metadata(REFERENCE.read_bytes())
    mod, ids = metadata((folder/'meta.ini').read_bytes())
    require(ids == pinned, 'Installed Workshop ownership differs from the verified original.')
    return mod, ids


def payload(ids):
    with zipfile.ZipFile(PACKAGE) as z:
        files = {p.filename: z.read(p) for p in z.infolist() if not p.is_dir()}
    require(all(n.startswith(MOD + '/') and '..' not in Path(n).parts for n in files),
            'Unexpected archive path.')
    key = MOD + '/meta.ini'
    mod, _ = metadata(files[key], owner=False)
    require(mod['version'] == VERSION and mod['tags'] == 'pets,coop,Misc' and mod['coop'] == 'required',
            'Expected the standard Growth build for the current VERSION.')
    # Retain the exact strings the game wrote, including the decimal suffix.
    footer = '[leave blank]\n' + ''.join(f'{k}="{ids[k]}"\n' for k in ('workshop_id', 'author_id'))
    files[key] = files[key].rstrip() + b'\n' + footer.encode()
    require(metadata(files[key]) == (mod, ids), 'Ownership did not survive packaging.')
    return mod, files


def run(folder, stage):
    current, ids = read_owner(folder)
    expected, files = payload(ids)
    if stage:
        path = PRIVATE / f'update-{ITEM}-{VERSION}.zip'
        with tempfile.TemporaryDirectory(dir=PRIVATE) as tmp:
            tmpfile = Path(tmp) / path.name
            with zipfile.ZipFile(tmpfile, 'x', compression=zipfile.ZIP_DEFLATED) as z:
                for name, data in files.items():
                    z.writestr(name, data)
            with zipfile.ZipFile(tmpfile) as z:
                require(sorted(z.namelist()) == sorted(files) and
                        all(z.read(k) == v for k, v in files.items()), 'Staged package differs.')
            os.replace(tmpfile, path)
        print(f'Owner update staged only: {path}')
    else:
        require(current == expected, 'Installed mod fields or version differ from the current build.')
        paths = list(folder.rglob('*'))
        require(not any(p.is_symlink() for p in paths), 'Unexpected link in the upload folder.')
        installed = {MOD + '/' + p.relative_to(folder).as_posix(): p for p in paths if p.is_file()}
        require(set(installed) == set(files), 'Unexpected or missing files in the upload folder.')
        for name, p in installed.items():
            if name != MOD + '/meta.ini':
                require(p.read_bytes() == files[name], f'Upload file differs: {name}')
        print(f'Checked {len(files)} files for {TITLE} {VERSION}. Existing item {ITEM}, owner matches.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--stage', type=Path, metavar='AUTHOR_FOLDER')
    mode.add_argument('--check', type=Path, metavar='AUTHOR_FOLDER')
    args = parser.parse_args()
    try:
        run(args.stage or args.check, bool(args.stage))
    except (ValueError, OSError, KeyError, configparser.Error, zipfile.BadZipFile) as exc:
        parser.exit(1, f'STOP. Do not upload. {exc}\n')
