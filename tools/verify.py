"""Read-only smoke test of every package, PNG header, frame and preview source."""
import csv
import localization as loc
import hashlib
import io
import base64
import configparser
import json
import re
import struct
from pathlib import Path
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
version = (ROOT / 'VERSION').read_text().strip()
identity = json.loads((ROOT/'content/identity.json').read_text())
assert identity['name'] == identity['folder'] == 'Little Language Models'
assert identity['id'] == 'fishy.littlelanguagemodels'
stem = identity['name'].replace(' ', '-')
page = (ROOT / 'Preview.html').read_text()
review = json.loads(page.partition('const data=')[2].partition(';\nconst el=')[0])
anims = 'idle run idle2 sleep sniff howl bark sit paw rollover playdead headshake headtilt'.split()
def png(raw, count, width=34, height=17):
    assert raw[:8] == b'\x89PNG\r\n\x1a\n'
    w, h, bits, mode = struct.unpack_from('>IIBB',raw,16)
    assert (w,h,bits,mode)==(width*count,height,8,6)
    data = bytearray()
    idx=8
    while idx<len(raw):
        length, kind = struct.unpack_from('>I4s',raw,idx)
        idx+=8
        body=raw[idx:idx+length]
        assert zlib.crc32(kind+body)==struct.unpack_from('>I',raw,idx+length)[0]
        if kind==b'IDAT':
            data+=body
        idx+=length+4
    rows=zlib.decompress(data)
    span=w*4+1
    assert len(rows)==h*span and not any(rows[::span])
    alpha=[rows[i*span+4:(i+1)*span:4] for i in range(h)]
    heights=[]
    cells=[]
    for frame in range(count):
        block=[r[frame*width:(frame+1)*width] for r in alpha]
        assert set(b''.join(block))=={0,255}
        if width==34:
            assert not any(r[0] or r[-1] for r in block)
        heights.append(h-next(y for y,row in enumerate(block) if any(row)))
        cells.append(tuple(rows[offset:offset+width*4] for offset in
                           (y*span+1+frame*width*4 for y in range(h))))
    return heights, any(alpha[-1]), cells

def motion(frames, actor, stage):
    """Check exported pixels, independent of the pose generator."""
    def pixels(image):
        return {(x,y,row[4*x:4*x+4]) for y,row in enumerate(image)
                for x in range(34) if row[4*x+3]}

    rest=frames['idle'][0]
    # Use the skin pixels below the chin. The spark and head extend past the hand.
    def hand_tip(frame):
        return max(x for x,y,c in pixels(frame) if y >= 12 and c == bytes.fromhex('ffd9acff'))
    assert [hand_tip(f) for f in frames['run'][4:]] == [24]*4, (actor,stage,'run hand')
    if actor=='gemini':
        assert hand_tip(rest)==26
        assert all(hand_tip(f)==25 for f in frames['idle2']), (stage,'spark hand')
    roll=frames['rollover']
    assert len(roll)==8 and roll[-1]==rest and len(set(roll[1:7]))==6
    for i,cell in enumerate(roll[1:7],1):
        # The tucked silhouette stays compact. A second upright sprite
        # leaves a stationary tail, feet or face through the rotating poses.
        xs=[x for row in cell for x in range(34) if row[4*x+3]]
        assert max(xs)-min(xs)<20, (actor,stage,'wide roll',i)
        if i>1:
            turned=pixels(cell)
            assert len(turned & pixels(roll[1]))<len(turned)//2, (actor,stage,'ghost',i)
    # Face movement must leave the boots and hem anchored.
    def eyes(cell):
        return sorted(x for row in cell for x in range(34)
                      if row[4*x:4*x+4]==bytes.fromhex('211830ff'))
    tilt=frames['headtilt']
    shake=frames['headshake']
    assert all(cell[13:]==rest[13:] for cell in tilt+shake), (actor,stage,'feet')
    assert len(eyes(rest))==2
    for offset in (1,2):
        assert eyes(tilt[offset])==[x+offset for x in eyes(rest)]
    assert sum(eyes(shake[0]))>sum(eyes(shake[1]))>sum(eyes(shake[2]))
    assert eyes(shake[2])==sorted(36-x for x in eyes(rest)) and shake[-1]==rest
    for action,n in [('bark',9),('howl',12)]:
        cells=frames[action]
        assert len(cells)==n and cells[0]==cells[-1]==rest
        assert len({cell[13:] for cell in cells})>=3, (actor,stage,action,'static body')
    assert frames['bark'][2][13:]!=rest[13:]

def voices(z, root, init):
    banks=json.loads((ROOT/'content/voices.json').read_text())
    expected={'deepseek':(.85,.25),'gpt':(1.,.55),'claude':(.95,.35),'gemini':(1.2,.7)}
    assets=set()
    assert set(review['chars'])==set(expected)
    for actor,(speed,prey) in expected.items():
        data=review['chars'][actor]
        assert (data['speed'],data['prey'],data['voice'])==(speed,prey,1.)
        key='bc_'+actor
        breed=init.split(f'PetBreedAdd("{key}_01", ',1)[1].split('sprites:',1)[0]
        for field,value in [('voice',1.),('prey',prey),('speed',speed)]:
            assert f'{field}: {value},' in breed, (actor,field)
        prefix=init.split(f'PetSpeciesExists("{key}")',1)[1].split(f'PetSpeciesAdd("{key}", _{key}_spec)',1)[0]
        slots=prefix.split('sounds: { ',1)[1].split(' }',1)[0]
        assert f'StructRemove(_{key}_spec, "sounds")' in prefix
        assert 'howl:' not in slots and 'yowl:' not in slots
        groups=banks[data['like']]
        assert set(groups)==({'meow','mew','hiss','screech','purr'} if actor=='gemini' else {'bark','pant'})
        for group,keys in groups.items():
            ids=[f'fishy_{key}_{clip}' for clip in keys]
            assert group+': '+json.dumps(ids) in slots
            for sound,clip in zip(ids,keys):
                filename=f'{actor}-{clip}.ogg'
                rel='sounds/'+filename
                assert prefix.count(f'SoundLoad("{sound}", "{rel}")')==1
                blob=z.read(root+rel)
                assert blob==(ROOT/'design/voices'/filename).read_bytes()
                assert blob.startswith(b'OggS') and b'\x01vorbis' in blob[:64]
                assert blob[39]==1 and struct.unpack_from('<I',blob,40)[0]==44100
                assets.add(rel)
    assert len(assets)==init.count('SoundLoad(')==38
    assert assets=={p[len(root):] for p in z.namelist() if p.endswith('.ogg')}

for key,filename in [('words','words'),('context','context'),('chars','characters')]:
    assert review[key]==json.loads((ROOT/'content'/f'{filename}.json').read_text())
for actor,atlas in review['atlas'].items():
    heights=[]
    for stage in ['adult','youth']:
        frames={}
        for anim,row in atlas[stage].items():
            if anim=='bed_sleep':
                continue  # The taller hover strips are checked against the ZIP below.
            img=base64.b64decode(row['src'])
            height, grounded, frames[anim]=png(img,row['frames'])
            assert grounded,(actor,stage,anim)
            if anim=='idle':
                heights.append(height[0])
            if anim=='bowl':
                assert img==(ROOT/f'design/bowl-{stage}.png').read_bytes()
        motion(frames,actor,stage)
    assert heights[0]>heights[1]
    print(f'{actor}  adult {heights[0]} px / youth {heights[1]} px')
stages=['adult','youth']
with zipfile.ZipFile(ROOT/'dist'/f'{stem}-growth-{version}.zip') as z:
    assert z.testzip() is None
    root=identity['folder']+'/'
    assert all(name.startswith(root) and '..' not in Path(name).parts for name in z.namelist())
    init=z.read(root+'init.script').decode()
    meta=z.read(root+'meta.ini').decode()
    assert z.read(root+'icon.png') and z.read(root+'CREDITS.md')
    assert '[net]' not in meta and 'ModPost' not in init
    config=configparser.ConfigParser(interpolation=None)
    config.read_string(meta)
    mod=config['mod']
    assert mod['version']==version and mod['id']==identity['id']
    assert mod['name']==identity['name'] and mod['author']=='fishy'
    assert init.startswith('-- '+identity['name']+'.')
    assert mod['coop']=='required' and config.sections()==['mod']
    assert not {'workshop_id','author_id'}.intersection(mod)
    assert mod['tags'].split(',')==['pets','coop','Misc']
    assert all(c['name'] in mod['description'] for c in review['chars'].values())
    assert 'Underdogs' in mod['description'] and 'GITHUB_URL' not in meta
    assert z.read(root+'CREDITS.md')==(ROOT/'content/CREDITS.md').read_bytes()
    expected={'init.script','meta.ini','icon.png','CREDITS.md','lang/english.csv'}
    expected.update(path for path, _ in loc.files())
    lang_files={path:z.read(root+path) for path,_ in loc.files()}
    loc.verify_catalogs(lang_files, init)
    assert 'language_changed' in init and 'Translate(_lines[bc_actor.pos])' in init
    assert mod['description']==identity['description']
    expected.update(re.findall(r'file: "([^"]+\.png)"',init))
    expected.update(re.findall(r'SoundLoad\("[^"]+", "([^"]+\.ogg)"\)',init))
    expected.update(re.findall(r'"(items/[a-z_]+\.png)"',init))
    expected.update(re.findall(r'"(home/[a-z-]+\.png)"',init))
    assert (ROOT/'content/bunker.script').read_text() in init
    assert 'ObjectAddScript("obj_player", "step_end_event"' in init
    # Approved six-frame strips. Hash the actual bytes in the shared ZIP.
    for size,w,h,digest in [
        ('small',11,15,'926a6c326de0ebeea744e051de98c960e9816338e1817c2649cc6a4186aac1df'),
        ('large',13,18,'e83647556ac92c70883d3d23b15010299cc07e6b4bcfd2de142da9180599ffd7')
    ]:
        image=z.read(root+f'home/digital-{size}.png')
        assert hashlib.sha256(image).hexdigest()==digest, size
        assert struct.unpack_from('>IIBB',image,16)==(w*6,h,8,6)
        assert review['digital'][size]==dict(w=w,h=h,frames=6,fps=3,src=base64.b64encode(image).decode())
        assert f'SpriteLoad("fishy_bc_digital_{size}", "home/digital-{size}.png", 6, false, {w//2}, {h-1})' in init
        assert f'SpriteSetSpeed("fishy_bc_digital_{size}", 3 / 60)' in init
    gpu=z.read(root+'home/gpu.png')
    assert review['gpu']==dict(w=26,h=15,origin=[13,7],frames=6,fps=3,src=base64.b64encode(gpu).decode())
    assert 'SpriteLoad("fishy_bc_gpu", "home/gpu.png", 6, false, 13, 7)' in init
    assert 'SpriteSetSpeed("fishy_bc_gpu", 3 / 60)' in init
    deck=png(gpu,6,26,15)[2]
    assert len(set(deck))==6
    assert len({tuple(row[3::4] for row in cell) for cell in deck})==1
    for x in (2,14):
        assert len({tuple(row[4*x:4*(x+10)] for row in cell[2:10]) for cell in deck})==3
    basin=z.read(root+'home/gpu-basin.png')
    assert review['basin']==dict(w=41,h=34,origin=[13,26],frames=42,src=base64.b64encode(basin).decode())
    assert 'SpriteLoad("fishy_bc_gpu_basin", "home/gpu-basin.png", 42, false, 13, 26)' in init
    phases=png(basin,42,41,34)[2]
    left=z.read(root+'home/gpu-basin-left.png')
    assert review['basin_left']==dict(w=41,h=34,origin=[28,26],frames=42,src=base64.b64encode(left).decode())
    assert 'SpriteLoad("fishy_bc_gpu_basin_left", "home/gpu-basin-left.png", 42, false, 28, 26)' in init
    left_phases=png(left,42,41,34)[2]
    for i,cell in enumerate(phases):
        assert tuple(row[:26*4] for row in cell[19:])==deck[i%6]
        assert tuple(row[15*4:] for row in left_phases[i][19:])==deck[i%6]
        # Above the deck the entire strip is bowl artwork. At deck height
        # only the outer margin flips. The LED and fan pixels stay put.
        for y,(right_row,left_row) in enumerate(zip(cell,left_phases[i])):
            margin=41 if y<19 else 15
            assert left_row[:4*margin]==b''.join(right_row[4*x:4*x+4] for x in range(40,40-margin,-1))
    assert len({tuple(row[26*4:] for row in cell) for cell in phases[-6:]})==1
    silver=bytes.fromhex('f3faffff')
    heights=[min(y for y,row in enumerate(cell) if silver in row) for cell in phases[::6]]
    assert heights[:5]==sorted(set(heights[:5])) and heights[5]<heights[4]==heights[6]
    for actor,atlas in review['atlas'].items():
        for age in stages:
            name=f'fishy_bc_bed_{actor}_{age}'
            path=f'home/{actor}-{age}.png'
            source=atlas[age]['bed_sleep']
            normal=atlas[age]['sleep']
            assert source['frames']==normal['frames']==6 and source['fps']==normal['fps']==3
            assert z.read(root+path)==base64.b64decode(source['src'])
            assert (source['w'],source['h'],source['origin'])==(34,29,[17,28])
            cells=png(z.read(root+path),6,34,29)[2]
            assert len(set(cells))==6
            curled=png(base64.b64decode(normal['src']),6)[2]
            assert len(set(curled))>=3
            if actor=='deepseek':
                assert all(silver in b''.join(pose) for pose in curled)
                assert all(silver not in b''.join(cell) for cell in cells)
            for cell,pose,offset in zip(cells,curled,[2,1,0,0,1,2]):
                # The floor nap makes room on the right for DeepSeek's bowl.
                # On the GPU the same pose is centered, with no second bowl.
                assert not any(any(row[3::4]) for row in cell[21:])
                shift=3*4 if actor=='deepseek' else 0
                for y,row in enumerate(pose):
                    for x in range(0,23*4 if shift else len(row),4):
                        if row[x+3]:
                            assert cell[y+offset][x+shift:x+shift+4]==row[x:x+4]
            assert f'SpriteLoad("{name}", "{path}", 6, false, 17, 28)' in init
            assert f'SpriteSetSpeed("{name}", 3 / 60)' in init
            assert f'bed_{age}: "{name}"' in init
    assert sorted(p for p in z.namelist() if not p.endswith('/'))==sorted(root+p for p in expected)
    assert 'Return Key' in mod['description'] and 'Solo and co-op.' in mod['description']
    assert 'test' not in mod['description'].lower()
    voices(z,root,init)
    reactions = (ROOT/'content/observations.script').read_text()
    assert reactions in init and 'GetInstanceOfObject("obj_pet_wolf")' in reactions
    assert 'obj_pet_puppet' not in init and 'ObjectGetAllInstances(' in reactions
    assert not re.search(r'\b(?:ModFetch|Coop(?!IsActive|Get)\w+)\(', reactions)
    events = re.findall(r'EventAssignFunction\("([^"]+)"',init)
    assert len(set(events)) == len(events) and init.count('TimerCreate(')==1
    assert {'enter_hub','enter_raid','raid_extracted','craft_completed','item_bought','draw_gui',
            'coop_player_downed','coop_player_revived','equipment_changed','item_repaired',
            'player_damaged','player_healed','weather_changed'} <= set(events)
    assert 'armor_broken' not in events and 'EquipmentGet("armor")' in reactions
    assert all(call+'(' in reactions for call in ('CameraGetView','MouseGuiX','MouseGuiY','StringHeight'))
    assert 'bc_refresh_nina()' in reactions and 'PickerOpen(' in reactions
    assert 'CoopGetLocalSlot()' in reactions and 'CoopGetPlayerState(' in reactions
    assert 'bc_lines = ' in init and 'bc_ui = ' in init
    for key, lines in review['context'].items():
        keys=[f'llm.{actor}.{key}.1' for actor in review['chars']]
        assert f'"{key}"' in reactions and f'{key}: {json.dumps(keys)}' in init, key
    for actor, atlas in review['atlas'].items():
        n = atlas['adult']['idle']['frames']
        assert f'SpriteLoad("fishy_bc_face_{actor}", "sprites/{actor}/adult/idle.png", {n},' in init
    items = {'bc_token','bc_tuna_rice','bc_reset_card','bc_book','bc_tpu','bc_return_key'}
    assert all(f'"{item}"' in init for item in items)
    assert 'TraderAddItem(' in init
    assert (ROOT/'content/items.script').read_text() in init
    assert init.count('EventAssignFunction("enter_hub"')==1
    assert 'EventAssignFunction("enter_hub", func()' in init and 'TraderExists("ud_keeper")' in init
    assert 'TraderClear(' not in init and 'TraderCreate(' not in init
    assert init.index('TraderRemoveItem("ud_keeper", _item)') < init.index('TraderAddItem("ud_keeper", _item, _count)')
    stock=re.findall(r'bc_nina_stock\("([^"]+)", (\d+)\)',init)
    assert len(stock)==len(items) and {key:int(qty) for key,qty in stock} == {
        'bc_token':8, 'bc_tuna_rice':4, 'bc_reset_card':4, 'bc_book':4, 'bc_tpu':4, 'bc_return_key':2}
    assert 'WeaponCopy("bc_token", "dog_food")' in init
    assert 'ItemConsumableCreate("bc_token")' not in init
    for setter,value in [('ItemSetWeight',0.5),('ItemSetStackLimit',4),('ItemSetPriceValue',130),
                         ('ItemConsumableSetEnergy',4),('ItemConsumableSetThirst',-3),
                         ('ItemConsumableSetFatigue',0),('ItemConsumableSetRadiation',0)]:
        assert f'{setter}("bc_token", {value})' in init, setter
    assert 'CraftingRecipeCreate(CraftingType_Food, Base_Module_None, 0, [["dog_food",1],["cat_food",1]], ["bc_token",2])' in init
    assert 'ItemExists("scrap_material") and ItemExists("relay")' in init and '"rags"' not in init
    assert 'CraftingRecipeCreate(CraftingType_Extras, Base_Module_None, 0, [["scrap_material",1],["relay",1]], ["bc_return_key",1])' in init
    assert 'ItemSetPriceValue("bc_return_key", 90)' in init and 'ItemSetWeight("bc_return_key", 0.12)' in init
    assert init.count('bc_treat("')==4 and init.count('"tennis_ball"')==1
    assert init.count('ItemGrenadeSetThrowMax(')==1
    assert 'ItemGrenadeSetThrowMax("bc_return_key", 190)' in init
    assert 'ItemSetPriceValue(_id, 150)' in init and 'ItemSetWeight(_id, _weight)' in init
    assert 'ItemConsumableSetEnergy(_id, 0)' in init and 'ItemConsumableSetEnergy(_id, 4)' in init
    assert 'ItemConsumableSetThirst(_id, _thirst)' in init
    assert 'ItemSetScrap(_id, "material")' in init
    for key, name, recipe in [('bc_tuna_rice','llm.item.tuna_rice.name','Food, [["pet_biscuit",1]], 0.05, -3'),
                              ('bc_reset_card','llm.item.reset_card.name','Extras, [["paper",1],["scrap_material",2]], 0.05, -1'),
                              ('bc_book','llm.item.book.name','Extras, [["paper",1],["nail",1]], 0.25, -2'),
                              ('bc_tpu','llm.item.tpu.name','Extras, [["cat_treat",1]], 0.05, -3')]:
        declaration=next(row for row in init.splitlines() if f'bc_treat("{key}",' in row)
        assert f'"{name}"' in declaration and declaration.endswith('CraftingType_'+recipe+')')
    english=lang_files['lang/english.csv']
    labels={r['Descriptor']:r['Text'] for r in csv.DictReader(io.StringIO(english.decode()))}
    assert labels['llm.item.book.name']=='Book'
    assert labels['llm.item.token.name']=='Tokens'
    assert labels['llm.item.tuna_rice.name']=='Rice Ball'
    assert 'ItemSetDescription(_item, Translate(_key))' in init
    assert 'WeaponCopy(_id, _base)' in init and 'ItemSetScrap("bc_token", "food")' in init
    icons = 'token rice reset book tpu return return_flight'.split()
    assert {root+'items/'+n+'.png' for n in icons} == {n for n in z.namelist() if '/items/' in n and n.endswith('.png')}
    for icon in icons:
        size=9 if icon.endswith('_flight') else 16
        rel=f'items/{icon}.png'
        image=z.read(root+rel)
        assert struct.unpack_from('>IIBB',image,16)==(size,size,8,6)
        assert init.count(f'"{rel}"')==1
    assert init.count('PetSpeciesAdd(')==4 and init.count('PetBreedAdd(')==4
    assert init.rindex('PetSpeciesAdd(')<init.index('PetBreedAdd(')
    assert init.count('puppy_sprites:')==(4 if 'youth' in stages else 0)
    assert init.count('(')==init.count(')') and init.count('{')==init.count('}')
    files=re.findall(r'file: "(.+?)",\s*frames: (\d+),\s*fps: (\d+)',init)
    count=0
    assert len(files)==4*len(stages)*len(anims)==sum('/sprites/' in f and f.endswith('.png') for f in z.namelist())
    for file,n,fps in files:
        _,actor,age,anim=file[:-4].split('/')
        assert age in stages and anim in anims
        spec=review['atlas'][actor][age][anim]
        assert (int(n),int(fps))==(spec['frames'],spec['fps'])
        assert z.read(root+file)==base64.b64decode(spec['src'])
        count+=int(n)
    assert len(set(x[0] for x in files))==len(files)
    for actor,bank in review['words'].items():
        for action,value in bank.items():
            choices=value if isinstance(value,list) else [value]
            keys=[f'llm.{actor}.{action}.{i}' for i in range(1,len(choices)+1)]
            serialized=json.dumps(keys if isinstance(value,list) else keys[0])
            assert f'{action}: {serialized}' in init
            assert [labels[key] for key in keys]==choices
    print(f'Growth  {len(files)} native strips / {count} frames + GPU bed + 8 hover strips + 2 Digital Poop strips  OK')
