"""Build a bilingual, offline review from the actual English sources. No runtime translation."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def read(stem):
    return json.loads((ROOT / 'content' / (stem + '.json')).read_text(encoding='utf-8'))

actors, native, captions = map(read, ('characters', 'words', 'context'))
zh = read('review-zh-Hans')
labels = {
    'woof':'Ordinary call', 'woof_big':'Low call', 'yip':'High / young call',
    'growl':'Danger nearby', 'attack':'Attacking', 'yelp':'Companion hit',
    'howl':'Howl / song', 'whine':'Whine', 'huff':'Huff', 'hiss':'Hiss', 'purr':'Purr',
    'dig':'Digging', 'crunch':'Eating', 'bleh':'Dislikes food', 'dizzy':'After Spin',
    'hunt':'Chasing prey', 'hunt_got':'Caught prey', 'hunt_miss':'Lost prey',
    'heavy':'Pet pack overweight', 'praise':'Hunter praises pet', 'young_days':'Days to adulthood',
    'young_grown':'Grown up', 'young_home':'Stays home', 'player_damaged':'Hunter hit',
    'player_healed':'Hunter heals ≥5 HP', 'weather_changed':'Weather changes',
    'night':'Night · 21:00–04:59', 'emission':'Emission active',
    'extraction_started':'Countdown starts', 'extraction_cancelled':'Countdown cancelled'
}
# Alternatives for review only. A current line is the key so outdated edits fail fast.
edits = {
    'Rice yet?':'Is the rice ready?',
    'That rang!':'My ears are ringing!',
    'Steel hits dirt!':'My bowl doubles as a shovel!',
    "I'll eat some weight.":"I could eat a few supplies.",
    'Big flukes in [N] days.':'[N] days till my tail grows in.',
    'Threat close!':'Too close! Take cover!',
    'One more cell?':'Got a spare battery?',
    'Revising my position.':'I take it back. The room IS spinning.',
    'Likely within reach!':'I can catch it. Probably.',
    'Good dragon.':'Good job, little dragon.',
    'Close. Quiet.':"They're close. Quiet.",
    'Consider this a fine.':"There's a late fee.",
    'The index moved.':"The margins keep moving.",
    'Brief pursuit.':"Excuse me. A debt to collect.",
    'Edit your inventory.':'Your pack needs an editor.',
    'Extremely ready!':'Extremely, ridiculously ready!',
    'Last one there!':'Last one there does the dishes!',
    'Extremely, extremely full!':"My pack is EXTREMELY full!",
    'Save a wrap for my bowl.':'Save a bandage for my bowl.',
    'Dark. Stay inside my wings.':"It's dark. Stay under my wing.",
    'A circle. How difficult is it?':'Staying in the circle was optional?',
}
columns = ['ID', 'Companion', 'Source', 'Speaker', 'Trigger', 'English (current)',
           '简体中文（草案）', 'English (optional edit)']
rows = []
def add(actor, key, number, line, translation, experimental=False):
    speaker = 'Hunter' if key == 'praise' else 'Status' if key.startswith('young_') else 'Pet'
    source = 'Solo HUD' if experimental else 'Standard'
    ref = f'{actor}.{key}.{number}'
    def tokens(t):
        return sorted(re.findall(r'\[[A-Z]+\]', t))
    draft = edits.get(line, '')
    for value in [translation, draft or line]:
        if not value.strip() or tokens(value) != tokens(line) or len(value) > 42:
            raise ValueError(f'Check text or placeholders at {ref}')
    rows.append([ref, actors[actor]['name'], source, speaker, labels[key], line, translation, draft])

def many(value):
    return [value] if isinstance(value, str) else value

assert list(native) == list(actors) and set(zh) == set(native) | {'context'}
assert captions.keys() == zh['context'].keys()
for pos,actor in enumerate(actors):
    assert native[actor].keys() == zh[actor].keys()
    for key, value in native[actor].items():
        translated = zh[actor][key]
        assert type(value) is type(translated) and len(many(value)) == len(many(translated)), (actor,key)
        for i,(line,t) in enumerate(zip(many(value),many(translated)),1):
            add(actor,key,i,line,t)
    for key,values in captions.items():
        translations = zh['context'][key]
        assert len(actors) == len(values) == len(translations)
        add(actor,key,1,values[pos],translations[pos],True)
assert len({r[0] for r in rows}) == len(rows)
assert set(edits) <= {r[5] for r in rows}
out = ROOT / 'design'
with (out/'dialogue.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(columns)
    writer.writerows(rows)
# Use the first frame of each adult strip, already embedded in the preview.
preview = (ROOT/'Preview.html').read_text(encoding='utf-8')
data = json.loads(preview.partition('const data=')[2].partition(';\nconst el=')[0])
assert data['words'] == native and data['context'] == captions and data['chars'] == actors
portraits = {}
for key, character in actors.items():
    strip = data['atlas'][key]['adult']['idle']
    portraits[character['name']] = [strip['src'],strip['frames'],character['color'],character['alias']]
payload = json.dumps(dict(rows=rows, portraits=portraits),ensure_ascii=False).replace('</','<\\/')
template = Path(__file__).with_name('dialogue.html').read_text(encoding='utf-8')
(out/'dialogue.html').write_text(template.replace('/* DATA */',payload),encoding='utf-8')
for actor in actors.values():
    print(actor['name'],*[sum(r[1]==actor['name'] and r[2]==src for r in rows) for src in ['Standard','Solo HUD']])
print(len(rows),'bilingual entries,',len(edits),'optional English edits')
