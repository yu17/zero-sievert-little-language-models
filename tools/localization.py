"""Build the three in-game CSVs. English is the game's fallback for missing keys."""
import csv
import io
import json
from pathlib import Path
import re
import sys

CONTENT = Path(__file__).resolve().parents[1] / 'content'
LANGUAGES = ('english', 'chinese_simplified', 'chinese_traditional')
# Local editorial thresholds, not engine limits. Retain the approved long lines.
LONG_LINES = {'deepseek.hunt_miss.2':43, 'gpt.ally_revived.1':54,
              'gpt.armor_worn.1':49, 'gemini.other_treat.1':53}
PLACEHOLDERS = {'young_days':['[N]'], 'young_grown':['[NAME]'],
                'young_home':['[NAME]'], 'counts':['[B]', '[S]']}

def read(stem):
    return json.loads((CONTENT / (stem + '.json')).read_text(encoding='utf-8'))

def descriptor(ref):
    return 'llm.' + ref.replace('item.bc_', 'item.')

def catalogs():
    """Map stable review IDs to their three texts, in LANGUAGES order."""
    actors = list(read('characters'))
    chinese = [read('review-zh-Hans'), read('review-zh-Hant')]
    rows = {}

    def add(ref, texts, speech=False):
        if ref in rows or len(texts) != 3:
            raise ValueError(f'Duplicate or incomplete translation: {ref}')
        # Check the game contract even if a placeholder was lost in all three languages.
        required = PLACEHOLDERS.get(ref.split('.')[1], [])
        for i, value in enumerate(texts):
            if (not isinstance(value, str) or not value.strip()
                or sorted(re.findall(r'\[[A-Z]+\]', value)) != required
                or any(c in value for c in '\r\n|') or
                (speech and len(value) > (LONG_LINES.get(ref, 42) if i == 0 else 42))):
                raise ValueError(f'Check text, length or placeholders at {ref} ({LANGUAGES[i]}): {value!r}')
        rows[ref] = texts

    for actor, bank in read('words').items():
        for action, value in bank.items():
            choices = [value] + [lang[actor][action] for lang in chinese]
            choices = [v if isinstance(v, list) else [v] for v in choices]
            if len(set(map(len, choices))) != 1:
                raise ValueError(f'Choice count mismatch for {actor}.{action}')
            for i, texts in enumerate(zip(*choices), 1):
                add(f'{actor}.{action}.{i}', texts, True)
    for action, values in read('context').items():
        columns = [values] + [lang['context'][action] for lang in chinese]
        if not all(len(col) == len(actors) for col in columns):
            raise ValueError(f'Check roster for {action}')
        for i, actor in enumerate(actors):
            add(f'{actor}.{action}.1', [col[i] for col in columns], True)
    for key, texts in read('checkin').items():
        add('checkin.' + key, texts)

    # The small source CSV holds the remaining English item, adoption and log strings.
    with (CONTENT/'lang/english.csv').open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            key = row['Descriptor']
            ref = key[4:]
            if ref.startswith('item.'):
                ref = ref.replace('item.', 'item.bc_', 1)
            if descriptor(ref) != key or ref in ('mod.name', 'mod.api', 'mod.description'):
                raise ValueError(key)
            if ref.startswith('item.'):
                _, item, field = ref.split('.')
                pos = ('name', 'description').index(field)
                translated = [lang['items'][item][pos] for lang in chinese]
            else:
                translated = [lang['extra'][ref] for lang in chinese]
            add(ref, [row['Text'], *translated])
    return rows

def files(rows=None):
    if rows is None:
        rows = catalogs()
    for i, language in enumerate(LANGUAGES):
        stream = io.StringIO(newline='')
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['Descriptor', 'Text'])
        writer.writerows((descriptor(ref), texts[i]) for ref, texts in rows.items())
        yield 'lang/' + language + '.csv', stream.getvalue().encode('utf-8')

def verify_catalogs(package, init):
    rows = catalogs()
    for lang, (path, raw) in zip(LANGUAGES, files(rows)):
        call = f'LanguageAddStrings("{lang}", "{path}")'
        if package.get(path) != raw or call not in init or init.index(call) > init.index('PetSpeciesAdd('):
            raise ValueError(f'Missing or stale localization: {path}')
    expected = {descriptor(ref) for ref in rows}
    actual = set(re.findall(r'"(llm\.[a-z0-9_.]+)"', init))
    if expected != actual:
        raise ValueError(f'Unresolved or unused language keys: {sorted(expected ^ actual)}')

if __name__ == '__main__':
    rows = catalogs()
    for path, data in files(rows):
        out = Path(sys.argv[1]) / path
        out.parent.mkdir(exist_ok=True, parents=True)
        out.write_bytes(data)
    print('Localized strings per language:', len(rows))
    for ref, texts in rows.items():
        if ref in LONG_LINES and len(texts[0]) > 42:
            print(f'Check in game: {ref} ({len(texts[0])} characters)')
