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
MOD = IDENTITY['folder']
TITLE = IDENTITY['name']
ITEM = '3860904958'
VERSION = (ROOT / 'VERSION').read_text().strip()
PRIVATE = ROOT / 'workshop'
REFERENCE = PRIVATE / 'owner-meta.ini'
PACKAGE = ROOT / 'dist' / f"{TITLE.replace(' ', '-')}-growth-{VERSION}.zip"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def _parse_metadata(raw, owner):
    ini = configparser.ConfigParser(interpolation=None, strict=True)
    ini.read_string(raw.decode('utf-8-sig'))
    require(not ini.defaults() and ini.sections() == (['mod', 'leave blank'] if owner else ['mod']),
            'Expected the original game metadata sections.' if owner else 'Unexpected manual ZIP sections.')
    def fields(section):
        return {k: v[1:-1] if v.startswith('"') and v.endswith('"') else v
                for k, v in ini[section].items()}
    mod = fields('mod')
    require(mod.get('author') == 'fishy' and re.fullmatch(r'[A-Za-z0-9 ]+', mod.get('name', ''))
            and re.fullmatch(r'fishy\.[a-z0-9_.-]+', mod.get('id', '')), 'Wrong mod identity.')
    require(not {'workshop_id', 'author_id'}.intersection(mod), 'IDs belong under [leave blank].')
    if not owner:
        return mod, None
    ids = fields('leave blank')
    require(set(ids) == {'workshop_id', 'author_id'} and ids['workshop_id'] == ITEM,
            f'Expected Workshop item {ITEM} and its author ID.')
    require(re.fullmatch(r'[1-9][0-9]*(?:\.0+)?', ids['author_id']), 'Invalid author ID.')
    return mod, ids


def metadata(raw, owner=True):
    mod, ids = _parse_metadata(raw, owner)
    require(mod['name'] == TITLE == MOD and mod['id'] == IDENTITY['id'], 'Wrong mod identity.')
    return mod, ids


def original_owner():
    # The original author record predates the change to the in-game mod ID.
    return _parse_metadata(REFERENCE.read_bytes(), owner=True)


def read_owner(folder, *, allow_original=False):
    reference = REFERENCE.read_bytes()
    original, pinned = _parse_metadata(reference, owner=True)
    require(not folder.is_symlink(), 'Unexpected linked author folder.')
    require(not (folder/'meta.ini').is_symlink(), 'Unexpected linked metadata.')
    raw = (folder/'meta.ini').read_bytes()
    # Only the verified backup can supply Workshop IDs under a previous mod ID.
    if allow_original and folder.name == original['name'] and raw == reference:
        return original, pinned
    require(folder.name == MOD, f'Expected the verified original or the {MOD} folder.')
    mod, ids = metadata(raw)
    require(ids == pinned, 'Installed Workshop ownership differs from the verified original.')
    return mod, ids


def payload(ids):
    with zipfile.ZipFile(PACKAGE) as z:
        files = {p.filename: z.read(p) for p in z.infolist() if not p.is_dir()}
        require(len(files) == sum(not p.is_dir() for p in z.infolist()), 'Duplicate package entries.')
        require(all(n.startswith(MOD + '/') and '..' not in Path(n).parts for n in z.namelist()),
                'Unexpected archive path.')
    key = MOD + '/meta.ini'
    mod, _ = metadata(files[key], owner=False)
    require(mod['version'] == VERSION and mod['tags'] == 'pets,coop,Misc' and mod['coop'] == 'required',
            'Expected the standard Growth build for the current VERSION.')
    # The version alone cannot distinguish earlier builds without the six items.
    script = (ROOT/'content/items.script').read_bytes()
    icons = re.findall(r'"(items/[a-z_]+\.png)"', script.decode())
    require(script and script in files[MOD+'/init.script'] and icons and
            all(MOD+'/'+icon in files for icon in icons),
            'Item script or artwork is missing or outdated. Rebuild the standard ZIP.')
    # Retain the exact strings the game wrote, including the decimal suffix.
    footer = '[leave blank]\n' + ''.join(f'{k}="{ids[k]}"\n' for k in ('workshop_id', 'author_id'))
    files[key] = files[key].rstrip() + b'\n' + footer.encode()
    require(metadata(files[key]) == (mod, ids), 'Ownership did not survive packaging.')
    return mod, files


def run(folder, stage):
    current, ids = read_owner(folder, allow_original=stage)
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
