"""Derive the owner payload from the manual ZIP and check a local Workshop installation."""
import argparse
import configparser
import json
from pathlib import Path
import re
import zipfile

import localization as loc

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


def read_owner(folder):
    # The original record predates the rename. Only its Steam IDs are reused.
    _, pinned = _parse_metadata(REFERENCE.read_bytes(), owner=True)
    require(folder.name == MOD and not folder.is_symlink(), f'Expected the installed {MOD} folder.')
    require(not (folder/'meta.ini').is_symlink(), 'Unexpected linked metadata.')
    mod, ids = metadata((folder/'meta.ini').read_bytes())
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
    init = files[MOD+'/init.script'].decode()
    loc.verify_catalogs({k[len(MOD)+1:]:v for k,v in files.items()}, init)
    actors = list(loc.read('characters'))
    for trigger in loc.read('triggers'):
        line_ids = [f'llm.{actor}.{trigger}.1' for actor in actors]
        require(f'{trigger}: {json.dumps(line_ids)}' in init, 'Missing or outdated commentary: ' + trigger)
    require((ROOT/'content/observations.script').read_text() in init and
            all(f'{k}: "llm.checkin.{k}"' in init for k in loc.read('checkin')),
            'Missing or outdated companion commentary. Rebuild the standard ZIP.')
    home = re.findall(r'"(home/[a-z-]+\.png)"',init)
    require((ROOT/'content/bunker.script').read_text() in init and len(set(home))==13 and
            {'home/gpu.png','home/gpu-basin.png','home/gpu-basin-left.png'}.issubset(home) and
            all(MOD+'/'+name in files for name in home),
            'Missing or outdated bunker artwork. Rebuild the standard ZIP.')
    # Retain the exact strings the game wrote, including the decimal suffix.
    footer = '[leave blank]\n' + ''.join(f'{k}="{ids[k]}"\n' for k in ('workshop_id', 'author_id'))
    files[key] = files[key].rstrip() + b'\n' + footer.encode()
    require(metadata(files[key]) == (mod, ids), 'Ownership did not survive packaging.')
    return mod, files


def check(folder):
    current, ids = read_owner(folder)
    expected, files = payload(ids)
    require(current == expected, 'Installed mod fields or version differ from the current build.')
    paths = list(folder.rglob('*'))
    require(not any(p.is_symlink() for p in paths), 'Unexpected link in the upload folder.')
    installed = {MOD + '/' + p.relative_to(folder).as_posix(): p for p in paths if p.is_file()}
    require(set(installed) == set(files), 'Unexpected or missing files in the upload folder.')
    for name, p in installed.items():
        # The in-game uploader can quote fields and convert the INI to CRLF.
        if name != MOD + '/meta.ini':
            require(p.read_bytes() == files[name], f'Upload file differs: {name}')
    print(f'Checked {len(files)} files for {TITLE} {VERSION}. Existing item {ITEM}, owner matches.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', required=True, type=Path, metavar='AUTHOR_FOLDER')
    args = parser.parse_args()
    try:
        check(args.check)
    except (ValueError, OSError, KeyError, configparser.Error, zipfile.BadZipFile) as exc:
        parser.exit(1, f'STOP. Do not upload. {exc}\n')
