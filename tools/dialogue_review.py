"""Export the three-language review from the same banks used by the game."""
import argparse
import base64
from collections import Counter
import configparser
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import zipfile

import localization as loc
from localization import read

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--draft', action='store_true',
                    help='Review current sources using the existing package artwork.')
args = parser.parse_args()
actors, native, captions = map(read, ('characters', 'words', 'context'))
chinese = [read('review-zh-Hans'), read('review-zh-Hant')]
strings = loc.catalogs()
version = (ROOT/'VERSION').read_text().strip()
identity = read('identity')
archive = ROOT/'dist'/f"{identity['name'].replace(' ', '-')}-growth-{version}.zip"
prefix = identity['folder'] + '/'
with zipfile.ZipFile(archive) as package:
    files = {n[len(prefix):]:package.read(n) for n in package.namelist() if not n.endswith('/')}
init = files['init.script'].decode()
if not args.draft:
    loc.verify_catalogs(files, init)
    ini = configparser.ConfigParser(interpolation=None)
    ini.read_string(files['meta.ini'].decode())
    for field in ('name', 'description'):
        assert ini['mod'][field] == identity[field]
    assert ini['mod']['version'] == version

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
columns = ['ID','Companion','Source','Speaker','Trigger','English','简体中文','繁體中文',
           'Meme origin (English)','梗来源（简体中文）','梗來源（繁體中文）',
           'English reference','中文出处','繁中出處','Food & fetch','Revision v2 edits',
           'Check length in game','Traditional adaptation']
rows = []
memes = read('review-memes')
topic = re.compile(r'\b(rice|bowls?|lunch|kitchen|snacks?|eating|meals?|breakfast|dinner|seconds|bites?|hungry|tokens?|dessert|food|chips|TPU|Limit Reset Card|Return Key|edible)\b',re.I)

def origin(ref, text, lang):
    entry = memes['entries'].get(ref, {}).get(('en','zh','tw')[lang])
    if not entry or entry[0] != sha256(text.encode()).hexdigest()[:12]:
        return memes['classes']['pending'][lang], ''
    kind, _, key = entry[1].partition('/')
    label = memes['classes'][kind][lang]
    if not key:
        assert kind not in ('quote','catch','adapt')
        return label, ''
    source = memes['sources'][key]
    assert not source[2] or source[2].startswith('https://')
    assert kind!='quote' or source[2]
    return label + ' · ' + source[(0,1,3)[lang]], source[2]

def add(ref, actor, source, role, event, texts=None):
    if texts is None:
        texts = strings[ref]
    assert len(texts)==3 and all(t.strip() for t in texts), ref
    origins, urls = zip(*(origin(ref,t,i) for i,t in enumerate(texts)))
    entry = memes['entries'].get(ref, {})
    length = len(texts[0]) if source in ('Standard','Commentary') else 0
    food = source=='Items' or ref.split('.')[1] in ('crunch','bleh','craft_pair','craft_wafer',
           'buy_wafer','craft_treat','buy_treat','other_treat','get_key','supplies',
           'supplies_empty','supplies_stash','keys','counts') or topic.search(texts[0])
    rows.append([ref, actors[actor]['name'] if actor else 'Shared', source, role, event,
                 *texts, *origins, *urls, 'Yes' if food else '', entry.get('applied',''),
                 str(length) if length>42 else '', 'Yes' if entry.get('adapted') else ''])

for actor,bank in native.items():
    for key, words in bank.items():
        speaker = 'Hunter' if key=='praise' else 'Status' if key.startswith('young_') else 'Pet'
        for i in range(len(words) if isinstance(words,list) else 1):
            add(f'{actor}.{key}.{i+1}',actor,'Standard',speaker,labels[key])
    for key in captions:
        add(f'{actor}.{key}.1',actor,'Commentary','Pet',labels[key])
for key in read('checkin'):
    event = {'prompt':'Interaction prompt','counts':'Bag and stash totals',
             'wafers':'Supply count · meal','keys':'Supply count · toy'}.get(key,'Picker option')
    add('checkin.'+key,None,'Check-in','Menu',event)

icons = {}
items = {'bc_token':(None,'Meal','token'), 'bc_return_key':(None,'Fetch toy','return'),
         'bc_tuna_rice':('deepseek','Treat','rice'), 'bc_reset_card':('gpt','Treat','reset'),
         'bc_book':('claude','Treat','book'), 'bc_tpu':('gemini','Treat','tpu')}
for item,(actor,role,icon) in items.items():
    icons[item] = base64.b64encode(files['items/'+icon+'.png']).decode()
    for field,event in [('name','Item name'),('description','Tooltip')]:
        add(f'item.{item}.{field}',actor,'Items',role,event)
add('mod.name',None,'Interface','Menu','Mod title',[identity['name']]*3)
add('mod.description',None,'Interface','Menu','Short description',
    [identity['description']]+[lang['extra']['mod.description'] for lang in chinese])
for actor,profile in actors.items():
    add(actor+'.name',actor,'Interface','Menu','Species, breed and default name',[profile['name']]*3)
    add(actor+'.adopt',actor,'Interface','Menu','Adoption')
    for i,field in enumerate(('role','note')):
        add(actor+'.'+field,actor,'Preview','Profile',('Role','Character note')[i],
            [profile[field]]+[lang['profiles'][actor][i] for lang in chinese])
    for field,event in [('voice','Voice fallback'),('species','Register species'),('breed','Register breed')]:
        add(actor+'.log.'+field,actor,'Diagnostics','Log',event)
api = re.search(r'ShowMessage\("([^"]+needs Mod API 5\.)"\)',init)[1]
add('mod.api',None,'Interface','Notice','Missing API',[api]+[lang['extra']['mod.api'] for lang in chinese])
add('mod.nina',None,'Diagnostics','Log','Missing trader')
for tag,actor,moment,*texts in read('review-proposals'):
    add(f"{actor or 'shared'}.proposal.{tag}",actor,'Proposals','Pet',moment,texts)

assert len({r[0] for r in rows})==len(rows)
assert strings.keys() <= {r[0] for r in rows}
preview = (ROOT/'Preview.html').read_text(encoding='utf-8')
data = json.loads(preview.partition('const data=')[2].partition(';\nconst el=')[0])
assert data['words']==native and data['context']==captions and data['chars']==actors and data['triggers']==read('triggers')
portraits = {'Shared':['',0,'#edbd76','通用']}
for key,character in actors.items():
    strip = data['atlas'][key]['adult']['idle']
    portraits[character['name']] = [strip['src'],strip['frames'],character['color'],character['alias']]
payload = json.dumps(dict(rows=rows, portraits=portraits, icons=icons, version=version, draft=args.draft,
                          classes=memes['classes']),ensure_ascii=False).replace('</','<\\/')
template = Path(__file__).with_name('dialogue.html').read_text(encoding='utf-8')
out = ROOT/'design'
(out/'dialogue.html').write_text(template.replace('/* DATA */',payload),encoding='utf-8')
with (out/'dialogue.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(columns)
    writer.writerows(rows)
print(len(rows),'trilingual entries',dict(Counter(r[2] for r in rows)),sum(bool(r[15]) for r in rows),'revised lines')
