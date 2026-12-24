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
  hp:15, state:'idle', state_t:5, says:[], x:4, y:3
})
function game(local=1, id='claude') {
  const handlers = {}
  const g = {
    local, pets:[pet(id)], player:{x:0,y:0}, hp:100, hour:12, active:false, hud:true,
    inv:false, bag:{}, stash:{}, stock:[], draws:[], prompts:0, sprites:new Set(),
    EventAssignFunction(key,fn) { assert(!handlers[key], key); handlers[key] = fn },
    TimerCreate(t,fn,repeat) { assert(t===0.25 && repeat && !g.timer); g.timer = fn },
    GameIsInHub:()=>g.room==='hub', GameIsInRaid:()=>g.room==='raid',
    CoopIsActive:()=>g.local>=0, CoopGetLocalSlot:()=>Math.max(0,g.local),
    CoopGetPlayerTeam:slot=>slot===3?1:0,
    CoopGetPlayerState:slot=>{assert.equal(slot,g.local);return g.state},
    GetInstanceOfObject:key=>{assert.equal(key,'obj_pet_wolf');return g.pets[0]??-1},
    ObjectGetAllInstances:()=>g.pets, ObjectGetName:i=>i,
    InstanceExists:p=>g.pets.includes(p)||p===g.player,
    PlayerExists:()=>!!g.player, PlayerGetHP:()=>g.hp, PlayerGetMaxHP:()=>100,
    EquipmentGet:key=>{assert.equal(key,'armor');return g.armor},
    StructExists:(o,k)=>Object.hasOwn(o,k), StructSet:(o,k,v)=>o[k]=v, StructGet:(o,k)=>o[k],
    IsString:s=>typeof s==='string', IsNumber:Number.isFinite, IsArray:Array.isArray,
    ArrayPush:(a,v)=>a.push(v), ArrayLength:a=>a.length, StringReplace:(s,a,b)=>s.replace(a,b),
    TimeGetHour:()=>g.hour, EmissionIsActive:()=>g.active,
    InventoryIsOpen:()=>g.inv, HudGetIconRowEnd:()=>({visible:g.hud}),
    TraderExists:k=>k==='ud_keeper', bc_nina_stock:(k,n)=>g.stock.push([k,n]),
    InventoryItemCount:k=>g.bag[k]??0, StashItemCount:k=>g.stash[k]??0,
    SpriteLoad:s=>g.sprites.add(s), SpriteGet:s=>{assert(g.sprites.has(s));return s},
    StringWidth:(s,z)=>s.length*13*z, DrawRectangle:()=>{}, DrawSpriteExt:s=>g.draws.push(s),
    DrawText:(x,y,s)=>g.draws.push(s), PointDistance:(x,y,a,b)=>Math.hypot(x-a,y-b),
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
      g.event('draw_gui')
      if (!key) return assert.deepEqual(g.draws,[])
      assert.equal(g.bc_show?.key,key)
      assert.equal(g.draws[0],g.bc_actor.icon)
      assert.equal(g.draws[1],g.bc_actor.name)
      assert.equal(g.draws[2],g.bc_lines[key][g.bc_actor.pos])
      reached.add(key)
    },
    exit() { g.event('raid_extracted',g.player,7); g.pets=[pet(id)]; g.enter('hub') }
  }
  script.runInNewContext(g)
  return g
}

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
  assert.match(g.draws[3],/Token Wafers +Bag +0 +\/ +Stash +2 +Return Keys +Bag +4 +\/ +Stash +0/)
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

test('themed purchases win a single batch after menus, with a two-remark visit cap',()=>{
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
    g.tick(80);g.event('craft_completed','bc_token',2);g.tick(4);g.expect()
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
  g.tick();g.expect();g.exit();assert.equal(g.bc_story,'')
  g.enter('raid');retry(g);g.event('raid_extracted',g.player,7)
  g.pets=[];g.enter('hub');g.tick(35);g.pets=[pet()];g.tick();assert.equal(g.bc_story,'')
  g.enter('raid');retry(g);g.event('raid_extracted',g.player,7)
  g.pets=[pet('gpt')];g.enter('hub');assert.equal(g.bc_story,'')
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

test('armor requires the same equipped instance and healing needs two crossings',()=>{
  const g=game()
  for(const swap of ['same','copy','equipped']) {
    g.enter('raid');g.armor={item:'vest',durability:0}
    g.event('armor_broken',g.player,'vest');g.tick();g.expect('armor_broken')
    if(swap==='copy') g.armor={...g.armor}
    if(swap==='equipped') g.event('equipment_changed',g.player,'armor','vest','vest')
    g.armor.durability=10
    g.event('item_repaired','vest',0,10,'kit');g.tick()
    assert.equal(g.bc_patched,swap==='same')
    if(swap==='same') {
      g.expect('armor_repaired')
      g.exit();g.choose('last');g.expect('last_armor')
    }
  }
  g.enter('raid')
  const hp=(n,change,event)=>{g.hp=n;g.event('player_'+event,g.player,change,n);g.tick()}
  hp(55,45,'damaged');g.expect()
  hp(35,20,'damaged');g.expect('player_damaged')
  hp(40,5,'healed');g.tick(12);g.expect()
  hp(64,24,'healed');g.expect()
  hp(65,1,'healed');g.expect('player_healed')
  g.tick(80);hp(30,35,'damaged');hp(75,45,'healed');g.expect()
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
  g.enter('raid');g.active=false;g.hour=12;g.tick()
  g.event('weather_changed','sun_1','rain_1')
  g.active=true;g.hour=22;g.tick();g.expect('emission')
})

test('every packaged situation has a positive playback case',()=>{
  const labels = JSON.parse(read('content/triggers.json'))
  assert.deepEqual([...reached].sort(),Object.keys(labels).sort())
})
