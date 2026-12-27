// Replay the packaged handlers against a small, local Mod API fixture. This
// checks event sequencing and copy, not Catspeak parsing or in-game UI layout.
const assert = require('node:assert/strict')
const test = require('node:test')
const vm = require('node:vm')
const fs = require('node:fs')
const path = require('node:path')
const {execFileSync} = require('node:child_process')
const root = path.resolve(__dirname, '..')
const read = name => fs.readFileSync(path.join(root, name), 'utf8')
const version = read('VERSION').trim()
const {folder} = JSON.parse(read('content/identity.json'))
const zip = path.join(root, 'dist', folder.replaceAll(' ', '-')+'-growth-'+version+'.zip')
const init = execFileSync('unzip', ['-p', zip, folder+'/init.script'], {encoding:'utf8'})
// Parse the actual UTF-8 package with a CSV reader, including quoted commas.
const catalogs = JSON.parse(execFileSync('python3',['-B','-c',`
import csv, io, json, sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
    print(json.dumps({p.split('/')[-1][:-4]:{r['Descriptor']:r['Text']
          for r in csv.DictReader(io.StringIO(z.read(p).decode('utf-8-sig')))}
          for p in z.namelist() if '/lang/' in p and p.endswith('.csv')}))
`,zip], {encoding:'utf8'}))
const start = init.indexOf('bc_refresh_nina = func')
assert(start > 0 && init.includes(read('content/observations.script')))
const tokens = {and:'&&', or:'||', func:'function'}
const code = init.slice(start, init.lastIndexOf('}')).replace(
  /"(?:[^"\\]|\\.)*"|--[^\n]*|\b(?:and|or|func)\b/g,
  s => s.startsWith('--') ? '' : tokens[s] || s)
const script = new vm.Script(code)
const reached = new Set()
const pet = (id='claude') => ({
  object_index:'obj_pet_wolf', species_id:'bc_'+id, breed:'bc_'+id+'_01',
  hp:15, state:'idle', state_t:5, says:[], x:4, y:3, z:0, image_alpha:1
})
function game(local=1, id='claude') {
  const handlers = {}
  const steps = {}
  const instances=key=>({obj_pet_wolf:g.pets,obj_pet_poo:g.piles,obj_pet_bed:g.bed?[g.bed]:[]})[key]??[]
  const g = {
    language:'english', bc_tips:[], tips:{},
    ItemExists:()=>true, ItemSetDescription:(id,line)=>{g.tips[id]=line},
    Translate:key=>catalogs[g.language]?.[key]??catalogs.english[key]??key,
    local, pets:[pet(id)], player:{x:0,y:0}, hp:100, hour:12, active:false, hud:true,
    inv:false, bag:{}, stash:{}, stock:[], draws:[], prompts:0, sprites:new Set(),
    piles:[], rates:{}, bed:undefined,
    EventAssignFunction(key,fn) { assert(!handlers[key], key); handlers[key] = fn },
    ObjectAddScript(obj,key,fn) { assert.equal(obj,'obj_player'); assert(!steps[key]); steps[key]=fn },
    step(phase) { steps['step_'+phase+'_event'](g.player) },
    TimerCreate(t,fn,repeat) { assert(t===0.25 && repeat && !g.timer); g.timer = fn },
    GameIsInHub:()=>g.room==='hub', GameIsInRaid:()=>g.room==='raid',
    CoopIsActive:()=>g.local>=0, CoopGetLocalSlot:()=>Math.max(0,g.local),
    CoopGetPlayerTeam:slot=>slot===3?1:0,
    CoopGetPlayerState:slot=>{assert.equal(slot,g.local);return g.state},
    GetInstanceOfObject:key=>instances(key)[0]??-1,
    ObjectGetAllInstances:instances, ObjectGetName:i=>i,
    InstanceExists:p=>g.pets.includes(p)||g.piles.includes(p)||p===g.player||!!(g.bed&&p===g.bed),
    PlayerExists:()=>!!g.player, PlayerGetHP:()=>g.hp, PlayerGetMaxHP:()=>100,
    EquipmentGet:key=>{assert.equal(key,'armor');return g.armor},
    StructExists:(o,k)=>Object.hasOwn(o,k), StructSet:(o,k,v)=>o[k]=v, StructGet:(o,k)=>o[k],
    IsString:s=>typeof s==='string', IsNumber:Number.isFinite, IsArray:Array.isArray,
    IsStruct:s=>!!s && typeof s==='object' && !Array.isArray(s),
    ArrayPush:(a,v)=>a.push(v), ArrayLength:a=>a.length, StringReplace:(s,a,b)=>s.replace(a,b),
    TimeGetHour:()=>g.hour, EmissionIsActive:()=>g.active,
    InventoryIsOpen:()=>g.inv, HudGetIconRowEnd:()=>({visible:g.hud}),
    TraderExists:k=>k==='ud_keeper', bc_nina_stock:(k,n)=>g.stock.push([k,n]),
    InventoryItemCount:k=>g.bag[k]??0, StashItemCount:k=>g.stash[k]??0,
    SpriteLoad:s=>g.sprites.add(s), SpriteGet:s=>{assert(g.sprites.has(s));return s},
    SpriteSetSpeed(s,speed) { assert(g.sprites.has(s)); g.rates[s]=speed },
    Floor:Math.floor, StringEndsWith:(s,end)=>s.endsWith(end),
    view:{x:-316,y:-177,w:640,h:360}, mx:0, my:0, pad:false,
    CameraGetView:()=>g.view, MouseGuiX:()=>g.mx, MouseGuiY:()=>g.my, GamepadIsActive:()=>g.pad,
    Min:Math.min, Round:Math.round, Abs:Math.abs, Clamp:(v,a,b)=>Math.min(b,Math.max(a,v)),
    StringWidth:(s,z)=>s.length*13*z, StringHeight:(s,z)=>28*z,
    DrawRectangle:()=>g.panels++, DrawSpriteExt:s=>g.draws.push(s),
    DrawText(x,y,s,color,alpha=1,z=1) {
      g.texts.push({x,y,s,color,alpha,z})
      g.draws.push(s)
    },
    PointDistance:(x,y,a,b)=>Math.hypot(x-a,y-b),
    PickerIsOpen:()=>!!g.menu,
    PickerOpen(m) { if(g.blocked||g.menu) return false; g.menu=m; return true },
    InteractableAdd(k,x,y,r,label,fn) { g.prompts++; g.prompt={k,x,y,r,label,fn}; return true },
    InteractableRemove(k) { assert.equal(k,g.prompt.k);g.prompt=undefined },
    event:(id,...a)=>handlers[id](...a),
    tick(n=1) { for(let i=0;i<n;i++) g.timer(1) },
    enter(room) { g.state=g.room=room; g.event('enter_'+room); g.tick() },
    open() { g.prompt.fn(g.prompt.k,g.player) },
    choose(id) {
      if(!g.menu) g.open()
      const m=g.menu
      assert(m.tiles.some(t=>t.id===id),id)
      g.menu=undefined
      m.on_pick(id,'','')
      g.tick()
    },
    expect(key) {
      g.draws=[]
      g.texts=[]
      g.panels=0
      g.event('draw_gui')
      const manual=/^(supplies|quiet$|talkative$|last_)/.test(key)
      assert.equal(g.panels,manual?2:0)
      if (!key) return assert.deepEqual(g.draws,[])
      assert.equal(g.bc_show?.key,key)
      const text=g.Translate(g.bc_lines[key][g.bc_actor.pos])
      assert(!text.startsWith('llm.'))
      if (manual) {
        assert.deepEqual(g.draws.slice(0,3),[g.bc_actor.icon,g.bc_actor.name,text])
      } else {
        assert.deepEqual(g.draws,Array(5).fill(text))
        assert(g.texts.every(t=>t.alpha>0 && t.alpha<=1 && t.x>=0 && t.y>=0))
      }
      reached.add(key)
      return g.texts.at(-1)
    },
    exit() { g.event('raid_extracted',g.player,7); g.pets=[pet(id)]; g.enter('hub') }
  }
  script.runInNewContext(g)
  return g
}

const pile = big => ({
  object_index:'obj_pet_poo', x:31, y:27, depth:-27, big,
  sprite_index:big?'bigpoo':'poo',image_number:2,image_speed:1,image_index:0.25
})
const sleeper = (id,youth=false) => ({
  ...pet(id),in_bed:true,state:'sleep',image_index:2.6,image_number:6,image_speed:1,image_xscale:1,
  anim_key:'mod_bc_'+id+'_01'+(youth?'_puppy':'')+'_sleep',sprite_index:'ground'
})
const roster=['deepseek','gpt','claude','gemini']
const bedAtHome = () => ({
  object_index:'obj_pet_bed',x:5,y:2,depth:18,carried:false,
  sprite_index:'original_bed',image_speed:0,image_index:0,image_number:1
})
test('both digital sizes loop in two seconds for every species and age, even in Quiet',()=>{
  for (const local of [-1,0,1]) for (const id of roster) for (const young of [true,false]) {
    const g=game(local,id)
    g.pets=[sleeper(id,young)]
    g.bc_quiet=true
    g.piles=[pile(false),pile(true),pile(false)]
    const original=g.piles.map(p=>({...p}))
    g.enter('hub')
    for (const [i,p] of g.piles.entries()) {
      const sprite='fishy_bc_digital_'+(p.big?'large':'small')
      assert.deepEqual(p,{...original[i],sprite_index:sprite})
      assert.equal(6/(g.rates[sprite]*60*p.image_speed),2)
      p.image_number=6
      p.image_index=5.25
    }
    g.tick(4)
    assert(g.piles.every(p=>p.image_index===5.25))
    g.pets=[pet('vanilla')]; g.tick()
    for (const [i,p] of g.piles.entries()) {
      assert.equal(p.sprite_index,original[i].sprite_index)
      assert.equal(p.image_index,1.25)
    }
  }
})

test('native cleanup, new piles, register swaps, missing owner, room exit and unload',()=>{
  const g=game()
  g.enter('hub')
  const cleaned=pile(false)
  g.piles.push(cleaned);g.tick()
  const digital=cleaned.sprite_index
  assert.equal(digital,'fishy_bc_digital_small')
  g.piles=[];g.tick()
  assert.equal(g.piles.length,0)
  g.piles=[pile(true),pile(false)];g.tick()
  assert.equal(g.piles[1].sprite_index,digital)
  g.pets=[pet('gemini')];g.tick()
  assert.equal(g.piles[1].sprite_index,digital)
  g.pets=[];g.tick()
  assert.deepEqual(g.piles.map(p=>p.sprite_index),['bigpoo','poo'])
  assert.equal(cleaned.sprite_index,digital)
  g.pets=[pet()];g.tick()
  assert.equal(g.piles[1].sprite_index,digital)
  g.enter('raid')
  assert.deepEqual(g.piles.map(p=>p.sprite_index),['bigpoo','poo'])
  g.enter('hub');g.piles[0].sprite_index='foreign'
  g.event('mod_unload')
  assert.deepEqual(g.piles.map(p=>p.sprite_index),['foreign','poo'])
})

test('the GPU animates empty and carried, restoring placement state between draws even in Quiet',()=>{
  for(const local of [-1,0,1]) {
    const g=game(local)
    g.bed=bedAtHome()
    g.bc_quiet=true
    g.enter('hub')
    assert.equal(g.rates.fishy_bc_gpu,3/60)
    for(let n=0;n<=120;n++) {
      g.bed.carried=n>=60
      if(g.bed.carried)g.bed.x++
      const before={...g.bed}
      g.step('end')
      assert.deepEqual(g.bed,{...before,sprite_index:'fishy_bc_gpu',image_index:Math.floor(n/20)%6})
      if(n%2)g.event('draw_gui')
      g.step('begin');assert.deepEqual(g.bed,before)
    }
    for(const pets of [[],[pet('vanilla')],[pet(),pet()],[{...pet(),object_index:'obj_pet_puppet'}]]) {
      g.pets=pets;g.tick();g.step('end')
      assert.equal(g.bed.sprite_index,'original_bed')
    }
  }
})

test('a moved or replaced bed, room change and another animation leave no stale replacement',()=>{
  const g=game()
  g.bed=bedAtHome();g.enter('hub');g.step('end')
  g.bed=bedAtHome();g.event('draw_gui')
  assert.deepEqual(g.bed,bedAtHome())
  g.step('end')
  g.bed.sprite_index='other';g.bed.image_index=2
  g.step('begin')
  assert.equal(g.bed.sprite_index,'other');assert.equal(g.bed.image_index,2)
  g.bed={...bedAtHome(),image_number:4}
  g.step('end');assert.equal(g.bed.sprite_index,'original_bed')
  g.bed=bedAtHome();g.step('end')
  g.enter('raid');g.step('end');assert.deepEqual(g.bed,bedAtHome())
})

test('only actual bed sleep gets a hover strip during world drawing, with the native clock intact',()=>{
  for (const id of roster) for (const young of [true,false]) {
    const g=game(1,id)
    const p=sleeper(id,young)
    g.pets=[p];g.bed=bedAtHome();g.enter('hub')
    const before={...p}
    const bed='fishy_bc_bed_'+id+(young?'_youth':'_adult')
    g.step('end')
    assert.equal(g.bed.sprite_index,id==='deepseek'?'fishy_bc_gpu_basin':'fishy_bc_gpu')
    assert.deepEqual(p,{...before,sprite_index:bed})
    assert.equal(g.rates[bed],3/60)
    g.event('draw_gui');assert.deepEqual(p,before);assert.deepEqual(g.bed,bedAtHome())
    g.step('end');g.step('begin');assert.deepEqual(p,before);assert.deepEqual(g.bed,bedAtHome())
    g.step('end');g.event('mod_unload');assert.deepEqual(p,before);assert.deepEqual(g.bed,bedAtHome())
  }
})

test('the bowl follows DeepSeek’s facing through the drop and stays down through fan and hover loops',()=>{
  for(const local of [-1,0,1]) for(const young of [false,true]) for(const facing of [-1,1]) {
    const g=game(local,'deepseek'),p=sleeper('deepseek',young)
    g.pets=[p];g.bed=bedAtHome();g.enter('hub')
    p.image_xscale=facing
    const art=dir=>dir<0?'fishy_bc_gpu_basin_left':'fishy_bc_gpu_basin'
    for(let i=0;i<360;i++) {
      p.state_t=i
      p.image_index=(i/20)%6
      g.step('end')
      assert.equal(g.bed.sprite_index,art(facing))
      assert.equal(p.image_xscale,facing)
      assert.equal(g.bed.image_index,6*Math.min(6,Math.floor(i/5))+Math.floor(i/20)%6)
      assert.equal(p.image_index,(i/20)%6)
      g.step('begin');assert.deepEqual(g.bed,bedAtHome())
    }
    p.state='idle';g.step('end');assert.equal(g.bed.sprite_index,'fishy_bc_gpu')
    g.step('begin');p.state='sleep';p.state_t=1;p.image_xscale=-facing;g.step('end')
    assert.equal(g.bed.sprite_index,art(-facing));assert(g.bed.image_index<6)
    g.step('begin');g.bed.carried=true;g.step('end')
    assert.equal(g.bed.sprite_index,'fishy_bc_gpu');assert.equal(p.sprite_index,'ground')
  }
})

test('raise only native sleep words for the GUI pass and restore them before simulation or unload',()=>{
  for(const local of [-1,0,1]) for(const inBed of [true,false]) {
    const g=game(local),p=sleeper('claude')
    const word=text=>({text,dx:-1,t:42,rise:28,dy:4,col:15122090})
    p.in_bed=inBed
    p.says=[word('ZzZ'),word('zZz'),word('hello'),{...word('ZzZ'),rise:46},{...word('zZz'),dy:5},'other',{}]
    const before=JSON.stringify(p.says)
    g.pets=[p];g.bed=bedAtHome();g.enter('hub');g.bc_quiet=true
    const height=inBed?31:11
    g.step('end');g.event('draw_gui')
    assert.deepEqual(p.says.slice(0,5).map(w=>w.dy),[height,height,4,4,5])
    g.step('begin');assert.equal(JSON.stringify(p.says),before)
    g.step('end');g.event('mod_unload');assert.equal(JSON.stringify(p.says),before)
    g.enter('hub');g.step('end');p.says[0].dy=50;g.step('begin')
    assert.equal(p.says[0].dy,50)
    p.state='idle';g.step('end');assert.equal(p.says[1].dy,4)
    g.step('begin');g.pets=[{...p,state:'sleep',species_id:'dog'}];g.tick();g.step('end')
    assert.equal(p.says[1].dy,4)
  }
})

test('ground naps, carried or distant beds, transitions and non-owners keep their own art',()=>{
  const g=game(0)
  g.enter('hub')
  for(const [p,b] of [
    [{...sleeper('gpt'),in_bed:false},{}],
    [sleeper('claude'),null],[sleeper('claude'),{carried:true}],
    [sleeper('claude'),{x:18}],[sleeper('vanilla'),{}],
    [{...sleeper('deepseek'),anim_key:'wolf_run'},{}],
    [{...sleeper('deepseek'),state:'go_bed'},{}],
    [{...sleeper('gemini'),object_index:'obj_pet_puppet'},{}]
  ]) {
    g.pets=[p];g.bed=b && {...bedAtHome(),...b}
    g.tick();g.step('end');assert.equal(p.sprite_index,'ground');g.step('begin')
  }
  const p=sleeper('gpt')
  g.pets=[p];g.tick();g.step('end')
  assert.notEqual(p.sprite_index,'ground')
  p.sprite_index='waking'
  g.event('draw_gui');assert.equal(p.sprite_index,'waking')
  g.enter('raid');g.step('end');assert.equal(p.sprite_index,'waking')
})

test('solo, host and guest use only a unique local mod pet, including at draw time',()=>{
  for (const local of [-1,0,2]) {
    const g=game(local)
    g.enter('hub')
    assert.equal(g.stock.length,6)
    g.tick(4)
    assert.equal(g.prompts,1)
    g.pets[0].x++
    g.tick()
    assert.equal(g.prompts,2)
    g.event('craft_completed','bc_token',2)
    g.tick(3)
    g.expect('craft_pair')
    for (const state of ['spectating','dead','loading','downed','menu']) {
      if(local<0) break
      g.state=state
      g.expect()
    }
    g.state='hub'
    g.pets[0].says=['native']
    g.expect()
    g.pets[0].says=[]
    g.pets.push(pet())
    g.expect()
    for(const pets of [g.pets,[],[pet('vanilla')],[{...pet(),breed:'other'}],
        [{...pet(),object_index:'obj_pet_puppet'}],[{...pet(),hp:0}],[{...pet(),state:'sleep'}]]) {
      g.pets=pets; g.tick()
      g.event('craft_completed','bc_token',2)
      g.tick(3); g.expect()
      assert(!g.prompt)
    }
  }
})

test('overhead text stays above the native path, tracks the pet and zoom, yields to the cursor and fades',()=>{
  const g=game()
  const p=g.pets[0], view=g.view
  g.enter('raid')
  g.view=undefined
  g.event('weather_changed','sun_1','rain_1')
  g.tick();g.expect();assert(!g.bc_show)
  g.view=view;p.image_alpha=0.2;g.tick();g.expect();assert(!g.bc_show)
  p.image_alpha=1;g.tick()
  const a=g.expect('rain')
  assert(Math.abs(a.x+g.StringWidth(a.s,a.z)/2-960)<1 && a.y<486 && a.alpha===1)
  assert(a.y+g.StringHeight(a.s,a.z) <= (p.y-14-view.y)*1080/view.h-79)
  p.x+=10;p.z=3
  const b=g.expect('rain')
  assert.equal(b.x-a.x,30);assert.equal(b.y-a.y,-9)
  g.view={x:-156,y:-87,w:320,h:180}
  const c=g.expect('rain')
  assert.equal(c.x-a.x,60);assert(c.y<b.y)
  g.mx=c.x+1;g.my=c.y+10;g.expect()
  g.mx=c.x-38;assert.equal(g.expect('rain').alpha,0.5)
  g.pad=true;assert.equal(g.expect('rain').alpha,1)
  g.hud=false;g.expect();g.hud=true
  p.x=-160;g.expect();p.x=-156;assert.equal(g.expect('rain').x,8)
  p.x=14;g.tick(10)
  const d=g.expect('rain')
  assert(d.y<c.y && d.alpha<1)
  g.tick(2);g.expect()
  g.enter('hub');g.view=undefined;p.x=4;g.choose('quiet');g.expect('quiet')
})

test('native speech retires a visible caption, while fresh events wait or expire without writing says',()=>{
  for(const local of [-1,0,1]) {
    const g=game(local),p=g.pets[0]
    g.enter('raid')
    g.event('weather_changed','sun_1','rain_1');g.expect('rain')
    p.says=Object.freeze(['native']);g.expect()
    p.says=[];g.expect();assert.equal(g.bc_show,undefined)
    p.says=Object.freeze(['native'])
    g.event('weather_changed','rain_1','snow_1');g.tick(6);g.expect()
    p.says=[];assert.equal(g.expect('snow').alpha,1)
    p.state='howl';g.expect();p.state='idle';g.expect()
    p.says=Object.freeze(['native'])
    g.event('weather_changed','snow_1','rain_2');g.tick(16)
    p.says=[];g.expect()
  }
})

test('urgent or related lines take over on the next draw with a fresh rise and fade',()=>{
  const g=game()
  g.enter('raid')
  g.event('weather_changed','sun_1','rain_1')
  const start=g.expect('rain')
  g.tick(11);assert(g.expect('rain').alpha<1)
  g.hp=30;g.event('player_damaged',g.player,70,30)
  const urgent=g.expect('player_damaged')
  assert.equal(urgent.alpha,1);assert.equal(start.y,urgent.y)
  g.event('extraction_started',g.player,73,7)
  g.expect('player_damaged')
  g.tick(10);g.expect('player_damaged')
  g.hp=80;g.event('player_healed',g.player,50,80)
  assert.equal(g.expect('player_healed').alpha,1)
  g.tick(12);g.expect()
})

test('manual answers, inventory counts, private mute, menu failures and speaker swaps',()=>{
  const g=game()
  g.enter('hub')
  g.blocked=true; g.open(); assert(!g.menu)
  g.blocked=false; g.player.x=44;g.open();assert(!g.menu)
  g.player.x=0;g.open()
  assert(!g.menu.tiles.some(t=>t.id==='last'))
  g.choose('quiet'); g.expect('quiet')
  g.event('item_bought','bc_book',1,'ud_keeper');g.tick(20);g.expect()
  g.choose('supplies');g.expect('supplies_empty')
  g.stash.bc_token=2;g.bag.bc_return_key=4
  g.choose('supplies');g.expect('supplies_stash')
  assert.match(g.draws[3],/Tokens +Bag +0 +\/ +Stash +2 +Return Keys +Bag +4 +\/ +Stash +0/)
  g.bag.bc_token=1
  g.choose('supplies');g.expect('supplies')
  g.enter('raid');g.event('coop_player_downed',0,-1);g.tick();g.expect()
  g.enter('hub');g.choose('talkative');g.expect('talkative')
  g.open();g.pets=[pet('gemini')];g.choose('quiet')
  assert(!g.bc_quiet);g.expect()
  g.pets[0].state='trick';g.tick();assert(!g.prompt)
  g.pets[0].state='idle';g.tick()
  g.open();g.menu.on_close();g.menu=undefined
  assert.equal(g.bc_picker,-1)
})

test('themed purchases win a single batch after menus and a third distinct remark can play',()=>{
  for(const [id,item] of Object.entries({deepseek:'bc_tuna_rice',gpt:'bc_reset_card',claude:'bc_book',gemini:'bc_tpu'})) {
    const g=game(1,id)
    g.enter('hub');g.inv=true
    g.event('item_bought','bc_token',3,'ud_keeper')
    g.event('item_bought',item,1,'ud_keeper')
    g.event('item_bought','bc_return_key',1,'ud_keeper')
    g.tick(20);g.expect()
    g.inv=false;g.hud=false;g.tick();g.expect()
    g.hud=true;g.tick();g.expect('buy_treat')
    g.tick(80);g.event('craft_completed',item,1);g.tick(3);g.expect('craft_treat')
    g.tick(80);g.event('craft_completed','bc_token',2);g.tick(4);g.expect('craft_pair')
  }
  for (const [item,n,craft,line] of [['bc_token',4,true,'craft_wafer'],['bc_token',2,false,'buy_wafer'],
      ['bc_return_key',1,true,'get_key'],['bc_tpu',1,false,'other_treat']]) {
    const g=game();g.enter('hub')
    g.event('item_bought','bc_book',3,'other')
    g.event('item_bought','bc_book',0,'ud_keeper')
    g.event(craft?'craft_completed':'item_bought',item,n,'ud_keeper')
    g.tick(3);g.expect(line)
  }
  const g=game();g.enter('hub');g.inv=true
  g.event('craft_completed','bc_token',2);g.tick(124);g.inv=false;g.tick();g.expect()
  g.event('craft_completed','bc_token',2);g.event('craft_completed','bc_token',2)
  g.tick(3);g.expect('craft_wafer')
})

test('all seven bunker triggers can play once each, 20 seconds apart, across speaker swaps',()=>{
  const g=game()
  g.enter('hub')
  const events=[
    ['buy_wafer','bc_token',1],['craft_wafer','bc_token',4],['craft_pair','bc_token',2],
    ['get_key','bc_return_key',1],['buy_treat','bc_book',1],['craft_treat','bc_book',1],
    ['other_treat','bc_tpu',1]
  ]
  const act=([line,item,qty])=>{
    g.event(line.startsWith('craft')?'craft_completed':'item_bought',item,qty,'ud_keeper')
    g.tick(3)
  }
  act(events[0]);g.expect('buy_wafer')
  g.tick(76);act(events[1]);g.expect() // 19.75 s
  g.tick(1);act(events[1]);g.expect('craft_wafer')
  for(const e of events.slice(2)) {
    g.tick(77);act(e);g.expect(e[0]) // exactly 20 s
  }
  for(const e of events) {
    g.tick(80);act(e);g.expect()
  }
  g.pets=[pet('deepseek')];g.tick();act(events[0]);g.expect()
  g.enter('raid');g.enter('hub');act(events[0]);g.expect('buy_wafer')
})

test('a hidden HUD defers speech, stale purchases and repeated lines are dropped',()=>{
  const g=game()
  g.enter('hub')
  g.inv=true;g.event('item_bought','bc_book',1,'ud_keeper')
  g.pets=[pet()];g.inv=false;g.tick(4);g.expect()
  g.event('craft_completed','bc_token',2)
  g.pets[0].says=['native'];g.tick(5);g.expect()
  g.pets[0].says=[];g.tick();g.expect('craft_pair')
  g.tick(12);g.event('craft_completed','bc_book',1);g.tick(4);g.expect()
  g.tick(80);g.event('craft_completed','bc_token',2);g.tick(4);g.expect()
  g.event('craft_completed','bc_book',1);g.tick(4);g.expect('craft_treat')
  g.enter('raid');g.event('weather_changed','sun_1','snow_3')
  g.pets[0].state='downed';g.tick();g.pets[0].state='idle';g.tick();g.expect()
})

function retry(g) {
  g.event('extraction_started',g.player,73,7);g.tick();g.expect('extraction_started')
  g.inv=true
  g.event('extraction_cancelled',g.player,73,7);g.tick();g.expect()
  g.inv=false;g.tick();g.expect('extraction_cancelled')
  g.event('extraction_started',g.player,73,7);g.tick();g.expect('extraction_retry')
}
test('only a successful local retry survives one immediate hub transition',()=>{
  const g=game()
  g.enter('raid');retry(g);g.event('coop_player_extracted',0,7)
  g.enter('hub');assert.equal(g.bc_story,'')
  g.enter('raid');retry(g);g.exit()
  g.choose('last');g.expect('last_retry')
  g.enter('hub');assert.equal(g.bc_story,'')
  for(const reset of ['player_death','coop_session_ended','coop_host_changed','coop_session_started','mod_unload']) {
    g.enter('raid');retry(g);g.event('raid_extracted',g.player,7)
    g.event(reset);g.enter('hub');assert.equal(g.bc_story,'')
  }
  g.enter('raid');retry(g)
  g.event('extraction_cancelled',g.player,73,7);g.event('extraction_started',g.player,73,7)
  g.tick();g.expect('extraction_started');g.exit();assert.equal(g.bc_story,'')
  g.enter('raid');retry(g);g.event('raid_extracted',g.player,7)
  g.pets=[];g.enter('hub');g.tick(35);g.pets=[pet()];g.tick();assert.equal(g.bc_story,'')
  g.enter('raid');retry(g);g.event('raid_extracted',g.player,7)
  g.pets=[pet('gpt')];g.enter('hub');assert.equal(g.bc_story,'')
})

test('every distinct countdown and abort can speak, ignoring duplicate and mismatched events',()=>{
  for(const local of [-1,0,1]) {
    const g=game(local,'gemini')
    g.enter('raid')
    const start=(n)=>g.event('extraction_started',g.player,n,7)
    const abort=(n)=>g.event('extraction_cancelled',g.player,n,7)
    abort(8);g.expect()
    for(const [i,n] of [8,8,8,9,9].entries()) {
      start(n);g.expect(i===1?'extraction_retry':'extraction_started')
      start(n);abort(n+1);assert.equal(g.bc_attempts,i+1)
      g.tick(12);g.expect()
      start(n);g.expect()
      abort(n);g.expect('extraction_cancelled')
      g.tick(12);abort(n);g.expect()
    }
    g.enter('raid');start(8);abort(8);start(9);abort(8)
    g.expect('extraction_started');g.exit();assert.equal(g.bc_story,'')
  }
})

test('host and guest hear opposite sides, pairing one slot and excluding stale revives',()=>{
  const host=game(0),guest=game(1,'gemini')
  for (const g of [host,guest]) {
    g.enter('raid')
    g.event('coop_player_downed',3,-1);g.tick();g.expect()
    if(g===guest) g.state='downed'
    g.event('coop_player_downed',1,-1);g.tick()
    g.expect(g===host?'ally_down':undefined)
    g.event('coop_player_downed',2,-1);g.event('coop_player_revived',2);g.tick()
    assert(!g.bc_rescue)
    g.state='raid';g.event('coop_player_revived',1);g.tick()
    g.expect(g===host?'ally_revived':'revived')
    g.tick(12);g.event('coop_player_revived',1);g.tick();g.expect()
    g.event('coop_player_downed',1,-1);g.tick()
    g.expect(g===host?'ally_down':undefined)
    g.tick(12);g.event('coop_player_downed',1,-1);g.tick();g.expect()
    g.event('coop_player_revived',1);g.tick()
    g.expect(g===host?'ally_revived':'revived')
    g.exit();g.choose('last');g.expect('last_rescue')
  }
  for(const reason of ['left','joined','died','extracted','spectating','timeout']) {
    host.enter('raid');host.event('coop_player_downed',1,-1);host.tick()
    if(reason==='timeout') host.tick(241)
    else host.event('coop_player_'+reason,1)
    host.event('coop_player_revived',1);host.tick();host.expect()
    assert(!host.bc_rescue)
  }
})

test('rescue takes precedence over a retry, a delayed pet can return, a swap clears the story',()=>{
  const g=game(0)
  g.enter('raid');retry(g)
  g.event('coop_player_downed',1,-1);g.tick();g.expect('ally_down')
  g.event('coop_player_revived',1);g.tick();g.expect('ally_revived')
  g.event('coop_player_extracted',0,7);g.state='extracted';g.tick();g.expect()
  g.event('raid_extracted',g.player,7)
  g.pets=[];g.enter('hub');g.tick(8)
  g.pets=[pet()];g.tick();g.choose('last');g.expect('last_rescue')
  g.pets=[pet()];g.tick();g.expect();assert.equal(g.bc_story,'')
})

test('armor warns at 75, rearms at 85 and tolerates inventory view changes and partial repairs',()=>{
  const g=game()
  const wear=n=>{g.armor.durability=n;g.tick()}
  const fix=n=>{
    const old=g.armor.durability
    g.armor.durability=n
    g.event('item_repaired','vest',old,n,'kit');g.tick()
  }
  g.armor={item:'vest',durability:100}
  g.enter('raid');g.expect()
  wear(75.1);g.expect()
  wear(75);g.expect('armor_worn')
  g.tick(12);wear(69);g.expect()
  fix(84);g.expect();assert(!g.bc_patched)
  wear(74);g.expect()
  g.inv=true;g.armor={...g.armor};g.tick()
  fix(85);g.expect()
  g.inv=false;g.armor={...g.armor};g.tick();g.expect('armor_repaired')
  wear(65);g.expect('armor_worn')
  g.inv=true;g.armor={...g.armor};fix(90)
  g.inv=false;g.tick();g.expect('armor_repaired')
  g.exit();g.choose('last');g.expect('last_armor')
  g.armor={item:'vest',durability:55}
  g.enter('raid');g.expect()
  fix(90);g.expect('armor_repaired')
})

test('equipping a spare or repairing an unequipped vest cannot finish an armor exchange',()=>{
  for(const swap of ['copy','armor','armor slot','bag','removed','unconfirmed']) {
    const g=game()
    g.armor={item:'vest',durability:80}
    g.enter('raid')
    g.armor.durability=73
    g.tick();g.expect('armor_worn')
    if(swap==='copy') g.armor={...g.armor}
    if(swap.startsWith('armor')) g.event('equipment_changed',g.player,swap,'vest','vest')
    if(swap!=='bag') g.armor.durability=88
    if(swap==='removed') g.armor=undefined
    if(swap!=='unconfirmed') g.event('item_repaired','vest',73,88,'kit')
    g.tick()
    assert(!g.bc_patched,swap)
    g.expect(swap==='bag'?'armor_worn':undefined)
    g.exit();assert.equal(g.bc_story,'')
  }
})

test('health exchanges require recovery and a 30 second interval between warnings',()=>{
  const g=game()
  g.enter('raid')
  const hp=(n,change,event)=>{g.hp=n;g.event('player_'+event,g.player,change,n);g.tick()}
  hp(55,45,'damaged');g.expect()
  hp(35,20,'damaged');g.expect('player_damaged')
  hp(40,5,'healed');g.tick(12);g.expect()
  hp(64,24,'healed');g.expect()
  hp(65,1,'healed');g.expect('player_healed')
  g.tick(80);hp(30,35,'damaged');g.expect();hp(75,45,'healed');g.expect()
  g.tick(22);hp(35,40,'damaged');g.expect('player_damaged')
  g.tick(120);hp(55,20,'healed');hp(25,30,'damaged');g.expect()
  hp(65,40,'healed');g.expect('player_healed')
  hp(35,30,'damaged');g.expect('player_damaged')
})

test('a hit crossing both thresholds gives priority to the health warning',()=>{
  const g=game()
  g.armor={item:'vest',durability:90}
  g.enter('raid')
  g.armor.durability=70;g.hp=34
  g.event('player_damaged',g.player,66,34);g.tick();g.expect('player_damaged')
})

test('no initial night or emission, guest weather deduplication and emission priority',()=>{
  const g=game()
  g.hour=23;g.active=true;g.enter('raid');g.expect()
  g.hour=12;g.active=false;g.tick()
  const weather=(a,b)=>{g.event('weather_changed',a,b);g.tick()}
  weather('rain_1','rain_2');g.expect()
  weather('rain_2',42);g.expect()
  weather('unknown','fog_1');g.expect()
  for(const [a,b,line] of [['fog_1','rain_1','rain'],['rain_1','snow_3','snow'],['snow_3','fog_2','fog'],
      ['fog_2','sun_1','weather_changed'],['sun_1','rad_rain_2','rad_rain']]) {
    weather(a,b);g.expect(line)
    g.tick(81);weather(a,b);g.expect()
  }
  g.hour=21;g.tick();g.expect('night')
  g.active=true;g.tick();g.expect('emission')
  g.tick(81);g.expect()
  g.active=false;g.hour=12;g.tick()
  g.hour=21;g.tick();g.expect('night')
  g.hour=5;g.tick();g.expect()
  weather('rad_rain_2','rain_3');g.expect('rain')
  weather('rain_3','sun_1');g.expect('weather_changed')
  weather('sun_1','rain_1');g.expect('rain')
  g.tick(12);weather('rain_1','rain_2');g.expect()
  g.active=true;g.tick();g.expect('emission')
  g.enter('raid');g.active=false;g.hour=12;g.tick()
  g.event('weather_changed','sun_1','rain_1')
  g.active=true;g.hour=22;g.tick();g.expect('emission')
})

test('every packaged situation has a positive playback case',()=>{
  const labels = JSON.parse(read('content/triggers.json'))
  assert.deepEqual([...reached].sort(),Object.keys(labels).sort())
})

test('all three catalogs have the same keys and stable substitution tokens',()=>{
  assert.deepEqual(Object.keys(catalogs).sort(),['chinese_simplified','chinese_traditional','english'])
  const tokens=t=>(t.match(/\[[A-Z]+\]/g)||[]).sort()
  for (const bank of Object.values(catalogs)){
    assert.deepEqual(Object.keys(bank).sort(),Object.keys(catalogs.english).sort())
    for(const [key,value] of Object.entries(bank)){
      assert(value.trim() && !value.includes('|'),key)
      assert.deepEqual(tokens(value),tokens(catalogs.english[key]),key)
    }
  }
})
test('check-in, counts and tips switch locally while the other client stays in English',()=>{
  const host=game(0,'claude'), guest=game(1,'claude')
  for(const g of [host,guest]){
    g.enter('hub');g.bag.bc_token=3;g.stash.bc_return_key=2
    g.bc_tips.push({item:'bc_book',key:'llm.item.book.description'})
    g.choose('supplies');g.expect('supplies')
  }
  for(const [language,bag,stash] of [['chinese_simplified','背包','仓库'],['chinese_traditional','背包','倉庫'],['japanese','Bag','Stash']]){
    const pack=catalogs[language]??catalogs.english
    guest.language=language;guest.event('language_changed',language)
    assert.equal(guest.bc_show,undefined)
    assert.equal(guest.tips.bc_book,pack['llm.item.book.description'])
    guest.tick(4);guest.open()
    assert.equal(guest.Translate(guest.prompt.label),pack['llm.checkin.prompt'])
    assert.equal(guest.Translate(guest.menu.tiles[0].name),pack['llm.checkin.supplies'])
    guest.choose('supplies');guest.expect('supplies')
    assert.equal(guest.draws[2],pack['llm.claude.supplies.1'])
    assert(guest.draws[3].includes(bag+'  3') && guest.draws[3].includes(stash+'  2'))
    assert(!/\[[BS]\]/.test(guest.draws[3]))
    assert.equal(host.bc_show.text,catalogs.english['llm.claude.supplies.1'])
  }
})
test('automatic remarks use the local catalog for all 14 game language IDs',()=>{
  for(const language of ['english','chinese_simplified','chinese_traditional','italian','french','german','spanish_es','spanish_latam','pt_br','russian','polish','turkish','japanese','korean']){
    const g=game(1,'gemini')
    g.language=language;g.enter('raid')
    g.event('weather_changed','sun_1','rain_1');g.expect('rain')
    assert.equal(g.draws[0],(catalogs[language]??catalogs.english)['llm.gemini.rain.1'])
  }
})

test('switching languages clears old captions but preserves Quiet and bunker limits',()=>{
  const g=game(0,'claude')
  const change=language=>{
    g.language=language
    g.event('language_changed',language)
    assert.equal(g.bc_show,undefined)
    assert.equal(g.bc_next,undefined)
    g.tick(4)
    g.expect()
  }
  g.enter('hub')
  g.event('craft_completed','bc_token',2);g.tick(4);g.expect('craft_pair')
  change('chinese_simplified')
  g.event('craft_completed','bc_book',1);g.tick(4);g.expect()
  g.tick(80)
  g.event('craft_completed','bc_token',2);g.tick(4);g.expect()
  g.event('craft_completed','bc_book',1);g.tick(4);g.expect('craft_treat')
  assert.equal(g.draws[0],catalogs.chinese_simplified['llm.claude.craft_treat.1'])
  g.choose('quiet');g.expect('quiet')
  g.choose('supplies') // The pending answer already contains translated inventory counts.
  assert(g.bc_next.detail.includes('仓库'))
  change('chinese_traditional')
  assert(g.bc_quiet)
  g.choose('talkative');g.expect('talkative')
  assert.equal(g.draws[2],catalogs.chinese_traditional['llm.claude.talkative.1'])
})
