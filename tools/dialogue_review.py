"""Build a bilingual, offline review from the actual English sources. No runtime translation."""
from collections import Counter
import base64
import configparser
import csv
import io
import zipfile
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
    'young_grown':'Grown up', 'young_home':'Stays home'
}
labels.update(read('triggers'))
# Alternatives for review only. A current line is the key so outdated edits fail fast.
edits = {
    'That rang!':'My ears are ringing!',
    'Likely within reach!':'I can catch it. Probably.',
    'Good dragon.':'Good job, little dragon.',
    'Close. Quiet.':"They're close. Quiet.",
    'The index moved.':"The margins keep moving.",
}
columns = ['ID', 'Companion', 'Source', 'Speaker', 'Trigger', 'English (current)',
           '简体中文（草案）', 'English (optional edit)']
rows = []
def add(actor, key, number, line, translation, commentary=False):
    speaker = 'Hunter' if key == 'praise' else 'Status' if key.startswith('young_') else 'Pet'
    source = 'Commentary' if commentary else 'Standard'
    ref = f'{actor}.{key}.{number}'
    def tokens(t):
        return sorted(re.findall(r'\[[A-Z]+\]', t))
    draft = edits.get(line, '')
    for value in [line, translation, draft or line]:
        if not value.strip() or tokens(value) != tokens(line) or len(value) > 42:
            raise ValueError(f'Check text or placeholders at {ref}')
    rows.append([ref, actors[actor]['name'], source, speaker, labels[key], line, translation, draft])

def many(value):
    return [value] if isinstance(value, str) else value

assert list(native) == list(actors) and set(zh) == set(native) | {'context','items','profiles'}
assert captions.keys() == zh['context'].keys() == read('triggers').keys()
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

# The compiled package is the source of truth for labels, messages and item icons.
version = (ROOT/'VERSION').read_text().strip()
identity = read('identity')
prefix = identity['folder'] + '/'
archive = ROOT/'dist'/f"{identity['name'].replace(' ', '-')}-growth-{version}.zip"
with zipfile.ZipFile(archive) as package:
    files = {n[len(prefix):]: package.read(n) for n in package.namelist() if not n.endswith('/')}
init = files['init.script'].decode()
ini = configparser.ConfigParser(interpolation=None)
ini.read_string(files['meta.ini'].decode())
mod = ini['mod']
assert mod['version'] == version
translations = {r['Descriptor']:r['Text'] for r in csv.DictReader(io.StringIO(files['lang/english.csv'].decode()))}
assert all(json.dumps(row[5]) in init for row in rows)

def text(ref, actor, source, role, trigger, en, cn):
    assert en.strip() and cn.strip(), ref
    rows.append([ref, actors[actor]['name'] if actor else 'Shared', source, role, trigger, en, cn, ''])

for key,(en,cn) in read('checkin').items():
    assert f'{key}: {json.dumps(en)}' in init
    assert sorted(re.findall(r'\[[A-Z]+\]',en)) == sorted(re.findall(r'\[[A-Z]+\]',cn))
    label = {'prompt':'Interaction prompt','counts':'Bag and stash totals',
             'wafers':'Supply count · meal','keys':'Supply count · toy'}.get(key,'Picker option')
    text('checkin.'+key, None, 'Check-in', 'Menu', label, en, cn)

# Standard inventory items have literal setters. Throwables use the helper's arguments.
items = {}
for item_id, name in re.findall(r'ItemSetName\("([^"]+)", "([^"]+)"\)', init):
    description = re.search(r'ItemSetDescription\("'+item_id+r'", "([^"]+)"\)', init)[1]
    sprite = re.search(r'ItemSetSpriteInventory\("'+item_id+r'", "([^"]+)"\)', init)[1]
    icon = re.search(r'SpriteLoad\("'+sprite+r'", "([^"]+)"', init)[1]
    items[item_id] = (name,description,icon)
for line in init.splitlines():
    if re.search(r'bc_(?:copy_throwable|treat)\("',line):
        item_id,_,name,description,_,icon = re.findall(r'"([^"]+)"',line)[:6]
        items[item_id] = (translations.get(name,name),description,icon)
roles = {'bc_token':(None,'Meal'), 'bc_return_key':(None,'Fetch toy'),
         'bc_tuna_rice':('deepseek','Treat'), 'bc_reset_card':('gpt','Treat'),
         'bc_book':('claude','Treat'), 'bc_tpu':('gemini','Treat')}
assert items.keys() == roles.keys() == zh['items'].keys()
assert items['bc_book'][0] == 'Book'
icons = {}
for key,(actor,kind) in roles.items():
    name,description,icon = items[key]
    icons[key] = base64.b64encode(files[icon]).decode()
    assert len(zh['items'][key])==2
    for field,label,en,cn in zip(('name','description'),('Item name','Tooltip'),(name,description),zh['items'][key]):
        text(f'item.{key}.{field}', actor, 'Items', kind, label, en, cn)

text('mod.name', None, 'Interface', 'Menu', 'Mod title', mod['name'], mod['name'])
text('mod.description', None, 'Interface', 'Menu', 'Short description', mod['description'],
     '向 Nina 领养 DeepSeek、ChatGPT、Claude 或 Gemini。陪她长大，购买或制作六件物品，扔出回车键让她叼回来。支持单人和联机。需要 The Underdogs (and cats) DLC。非商业同人作品，角色设计参考 ZipZipPipe 和上善无形。')
titles = re.findall(r'title: "([^"]+)"', init)
assert len(titles) == len(actors)
for (key,c),title in zip(actors.items(),titles):
    name = c['name']
    assert name in title and f'names_f: ["{name}"]' in init and f'names_m: ["{name}"]' in init
    text(key+'.name',key,'Interface','Menu','Species, breed and default name',name,name)
    text(key+'.adopt',key,'Interface','Menu','Adoption',title,'领养 '+name)
    text(key+'.role',key,'Preview','Profile','Role',c['role'],zh['profiles'][key][0])
    text(key+'.note',key,'Preview','Profile','Character note',c['note'],zh['profiles'][key][1])

messages = re.findall(r'(?:ShowMessage|ModLog)\("([^"]+)"\)', init)
for line in messages:
    if line.endswith('needs Mod API 5.'):
        text('mod.api',None,'Interface','Notice','Missing API',line,'Little Language Models 需要 Mod API 5。')
    elif line.startswith('Nina unavailable.'):
        text('mod.nina',None,'Diagnostics','Log','Missing trader',line,'找不到 Nina。请使用工作台的“食物”和“杂项”分页。')
    else:
        match = re.search(r'bc_([a-z]+)(_01)?',line)
        key = match[1]
        if line.startswith('Voice load failed'):
            kind,cn = 'voice',f'{match[0]} 的语音加载失败，改用 DLC 音效。'
        else:
            assert line.startswith('Could not register'), line
            kind,cn = ('breed' if match[2] else 'species'),f'无法注册 {match[0]}'
        trigger = 'Voice fallback' if kind=='voice' else 'Register '+kind
        text(key+'.log.'+kind,key,'Diagnostics','Log',trigger,line,cn)
# These writing samples are deliberately excluded from the mod.
for tag,actor,moment,en,cn in read('review-proposals'):
    text(f"{actor or 'shared'}.proposal.{tag}", actor, 'Proposals',
         'Menu' if moment=='Noticeboard option' else 'Pet',moment,en,cn)
assert len({r[0] for r in rows}) == len(rows)
assert set(edits) <= {r[5] for r in rows}

changes = read('review-changes')
changed = set(changes['lines']) if changes['to']==version else set()
assert changed <= {r[0] for r in rows}
topic = re.compile(r'\b(rice|bowls?|spoon|lunch|kitchen|snacks?|eating|meal|meals|breakfast|dinner|seconds|bites?|hungry|wafers?|dessert|food|chips|TPU|Limit Reset Card|Return Key|dishes|forks|edible)\b',re.I)
columns += ['Food & fetch', 'Revised line']
for row in rows:
    food = row[2]=='Items' or row[0].split('.')[1] in ('crunch','bleh','craft_pair','craft_wafer','buy_wafer','craft_treat','buy_treat','other_treat','get_key','supplies','supplies_empty','supplies_stash','keys','counts') or topic.search(row[5])
    row.extend(['Yes' if food else '', 'Yes' if row[0] in changed else ''])

preview = (ROOT/'Preview.html').read_text(encoding='utf-8')
data = json.loads(preview.partition('const data=')[2].partition(';\nconst el=')[0])
assert data['words']==native and data['context']==captions and data['chars']==actors and data['triggers']==read('triggers')
portraits = {'Shared':['',0,'#edbd76','通用']}
for key,character in actors.items():
    strip = data['atlas'][key]['adult']['idle']
    portraits[character['name']] = [strip['src'],strip['frames'],character['color'],character['alias']]
payload = json.dumps(dict(rows=rows, portraits=portraits, icons=icons, version=version,
                          baseline=changes['from'] if changed else ''),ensure_ascii=False).replace('</','<\\/')
template = Path(__file__).with_name('dialogue.html').read_text(encoding='utf-8')
out = ROOT/'design'
(out/'dialogue.html').write_text(template.replace('/* DATA */',payload),encoding='utf-8')
with (out/'dialogue.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(columns)
    writer.writerows(rows)
print(len(rows),'bilingual entries',dict(Counter(r[2] for r in rows)),len(changed),'revised lines')
