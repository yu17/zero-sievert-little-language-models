# Little Language Models · Food, play and situational dialogue

ZERO Sievert 1.5.2 · Steam build 27578822 · Mod API 5

**Best demo sequence** — Offer DeepSeek a rice ball, watch her flip her basin, then play fetch with Gemini using the Return Key. In a raid, let a companion notice the hunter breaking armor or stepping out of an extraction. The most convincing second line remembers the first event. The items have a separate prototype. The new dialogue examples below are proposals.

[English and Chinese review](dialogue.html) · [Spreadsheet version](dialogue.csv) · [Published release](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958)

## What the game already lets you do

| Where | Player action | What to watch for |
| --- | --- | --- |
| Nina | Adopt, rename through the pet screen, swap at the Pet Register, leave a companion home or bring an adult along | Four custom species each have their own lines. One travels at a time. Youths stay in the bunker. Nina offers hats, but our sprites omit hat anchors. |
| Bunker | Pet or cuddle, check mood and wants, move the bed or bowl, call her to bed, clean up | Hunger, stomach fullness, energy, fun, affection and bond are separate. A pet may want a treat, fetch, attention or a nap. A sleeping, sad or tired pet may ignore a toy. |
| Feeding | Place food in the bowl, toss treats or reward a trick | Try cooked meat, meatballs, meat sandwiches, canned fish, cooked eggs or cheese. Discover a favorite and a disliked food. Bad food can cause a negative reaction. Preferences belong to the individual pet. |
| Play | Toss the tennis ball, encourage tricks, play the radio near the pet | Sit, Paw, Roll Over, Play Dead and Spin unlock at bond levels 1–5. Three successful rewards teach a trick. Refusal and confusion use Head Shake and Head Tilt. A favorite song can prompt a dance and Howl. A disliked track can get a whine. |
| Around the bunker | Let the pet roam, watch her idle near garden plots, toys or a fire, check the pack | She can dig, nap, greet the hunter or bring a gift. The gift table includes spoons, forks, batteries, paper and even a cassette. These would make good character moments. |
| Raid | Choose Defensive, Normal or Aggressive, watch the companion scout and listen for danger | Defensive retaliates, Normal guards nearby and Aggressive pursues nearby mutants. Pet AI can warn, fight, flee when hurt, point at eligible containers and pursue prey. A warning doesn't identify everything in the area. |
| Pack and recovery | Equip the pet, lighten her pack, treat wounds with a bandage or medikit after she gets home | The shared limit is 12 kg. An overloaded pet can carry the excess but loses scouting, hunting and fighting. A downed pet drops the pack contents and heads home. Use the pet's own inventory to check the weight. |
| Co-op | Inspect a teammate’s companion, pet her or give her a treat, watch for shared howls and fetch | The game tracks friendship with other pets. The owner and nearby players can see different local interactions. Test any new item with matching builds on both clients before advertising support. |

The game chooses when to act. The standard mod supplies animations, sounds and short word groups. It has no ambient dialogue timer of its own. The DLC's ordinary bark timer ranges from 12 to 30 eligible idle seconds, so actual gaps can be longer. Howl can mean a greeting or a musical response. Spin also uses the signature idle. At our 1.0× voice setting, the ordinary adult bark usually draws from just the three `woof` lines per character. This is the first pool worth expanding.

## Food, treats and toys are separate

The three dog-like species and cat-like Gemini inherit behavior through `like`. That field doesn't declare a diet. Neither registration function has a per-species menu of permitted food, toys, favorite items or new tricks. The stock bowl supports more than canned pet food. The observed path in this game build is as follows.

1. The bowl looks for an item's `pet_food` data first. Both canned pet foods specify 60 hunger, 5 fun and a happy reaction. The biscuit and cat treat specify 10 hunger, 2 fun and a happy reaction.
2. The DLC's separate `pet_food` table covers another 23 IDs including meat, fish, drinks, rotten food and chocolate. It is shared by pets. A "happy" base reaction can still meet an individual preference.
3. For other items, the game accepts a consumable with scrap type `food` and positive energy. The observed fallback is twice the energy, clamped to 5–40 hunger, with 0 base fun and a happy reaction. This makes a custom meal feasible using documented consumable functions. The preference pool can also consider eligible new food. Existing saved favorites are not forcibly changed.
4. Throwing and training check for a separate `pet_treat` record. The native trick reward routine searches the bag for an eligible treat and weighs its value. A Token that works in the bowl does not automatically count as a training reward. The co-op interaction with another player's pet has its own selection logic.
5. Fetch looks for `pet_toy` on the item. The stock tennis ball has 20 fun, 0.55 bounce and 0.7 friction. Tracking and return use the item ID. The display may still refer to a “ball” for a different shape. Simply creating a zero-damage throwable does not establish fetch behavior.

### Optional item study

[View the six items](kit.html) · [PNG sheet](kit.png) · [Item definitions](../content/items.script) · [Pixel grids](../art/pantry.rb)

All four companions share one **Token Wafer** meal and one **Return Key** fetch toy. The original tennis ball stays available. Character associations are themes, and the game still rolls individual preferences. These recipes are in the separate solo test build. The English names and descriptions go into the build. The Chinese names below are for review.

**Buy from Nina or craft immediately.** The item build registers Nina’s stock on bunker entry. Her next regular restock at 07:00 in-game has a base supply of eight Token Wafers, four of each treat and two Return Keys. The trader quantity setting can scale those numbers. Existing saves can retain the previous selection until the next restock. Close trade and sleep across 07:00 before checking both the food and general pages. The six workbench recipes require no module upgrades.

The game registers Nina (`ud_keeper`) after mod initialization. The `enter_hub` callback checks that she exists, removes only matching custom IDs from her restock list, then adds each available item once. This leaves cached offers and other traders alone. If Nina is unavailable, the recipes still work. Test both purchase and crafting, and check for duplicate stock after another bunker visit.

| Workbench | Item | Recipe | Intended behavior |
| --- | --- | --- | --- |
| Food | Token Wafer · 令牌脆饼 | 1 MRE → 2 wafers | Each wafer gives the hunter 20 energy. In a bowl, expect 40 pet hunger before modifiers. A missing bite and crumbs distinguish the T stamp from currency. |
| Extras | Return Key · 回车键 | Scrap material ×1 + Rags ×1 → 1 key | A rubber keycap with a 190-unit maximum throw. Check that each companion brings the same key back. The tennis ball still has a 220-unit range. |
| Food | Tuna Rice Ball · 三角饭团 | 1 pet biscuit → 1 rice ball | DeepSeek calls this a snack. She measures meals in basins. |
| Extras | Limit Reset Card · 额度重置卡 | 1 paper → 1 card | ChatGPT crossed out “Try again in 5 hours” and wrote “Now”. The printed reset is a joke. It has no effect on real accounts or gameplay timers. |
| Extras | Book · 书 | 1 paper + 1 duct tape → 1 book | Daily nutrition for Claude. |
| Extras | TPU · 张量处理器 | 1 relay → 1 TPU | Gemini asked for chips. This is what she meant. |

**All four treats are edible by design.** Eating the Limit Reset Card, Book or TPU is part of the joke. Keep the eating and training interactions. These three items use material scrap and give the hunter zero energy and no thirst effect. Claude’s book grants no skill points. Gemini’s TPU uses a relay so players can craft it without spending a valuable CPU.

**Engine limits.** The wafer uses documented item functions and an observed bowl fallback. The API has no published setter for `pet_toy` or `pet_treat`. The prototype uses the tennis ball, biscuit and cat treat as runtime templates through `WeaponCopy`. The documentation only promises weapon copies. Both treat templates include `pet_food` and `consumable` data. After a game update, check that the hunter's overrides apply only to the copies and that each treat can reward a trick. Verify throwing, fetch and same-item return independently.

## Make actions feel connected

The standard package contains **153** English strings. Of these, 133 are pet utterances, eight are spoken by the hunter and twelve are growth/status messages. The [separate solo experiment](../content/observations.script) has **28** additional fixed HUD captions. Those cover the hunter getting hit or healing, any weather change, night, emissions, and extraction starting or being cancelled. It runs during raids only. The prototype currently reacts to the first observation of night from 21:00 through 04:59 and heals of at least 5 HP. It shows a caption for about 2.5 seconds, with an eight-second ordinary cooldown and a five-second urgent cooldown. It also has the separate falling-basin portrait on DeepSeek's HP loss.

**One useful change before writing more captions** — A quick extraction cancellation currently competes with the start line's eight-second cooldown. Let one cancellation replace that specific countdown line, then stop commenting on repeated boundary crossings until the next attempt. Keep emissions and immediate danger above both. An open inventory can also cancel extraction, so the wording should work for either cause.

| Priority | Moment and evidence | Suggested line or action |
| --- | --- | --- |
| 1 · Raid | `extraction_started` → `extraction_cancelled` → restart at the same point | Claude first says “Please stay in the circle.” On cancellation, “A bold interpretation of ‘stay’.” On a successful second attempt, save the response for the bunker. |
| 1 · Raid | `armor_broken`, followed by `item_repaired` for that armor | ChatGPT warns “Armor's gone. Get behind me!” Later, “Protection restored. Mostly.” Healing alone never implies the armor is fixed. |
| 1 · Raid | `weather_changed(old,new)`, `EmissionIsActive()`, `TimeGetHour()` | Distinguish fog, snow, ordinary rain and radioactive rain. See below. Start with a generic line for unknown types. |
| 2 · Bunker | `raid_extracted` followed by `enter_hub` | Remember a cancelled extraction or a close call for one return. “Second time's the charm.” A simple save load also fires `enter_hub`, so only greet a return after confirmed extraction. |
| 2 · Bunker | `craft_completed`, `sleep_completed`, `base_module_built` and `base_module_upgraded` | DeepSeek counts freshly made portions. “Two wafers! So what's yours?” Gemini volunteers to test a new bed. Mention crafting only when the recipe completes. |
| 2 · Bunker or raid | `item_acquired`, `InventoryItemCount("fork")`, `StashItemCount` | Claude actually counts the forks. Save “Twelve forks. Two people.” for twelve, or use “Another fork. Are we opening a café?” for a repeat. The current `heavy` line is a joke picked at random when the **pet** is overloaded. Player item counts tell us nothing about her pack. |
| 3 · Bunker | `InteractableAdd` on a fixed noticeboard in `enter_hub`, then `PickerOpen` | Offer “Last raid”, “Check supplies” and “Quiet today”. Open it only when no other screen is active. `SpeakerAddDialogueAction` only accepts a mod-created speaker, so Nina's existing menu is outside this route. |
| 3 · Co-op | `coop_ping`, `coop_player_joined`, local equipment and health events | Short acknowledgments on the relevant player's screen. Suppress duplicate weather events and avoid names or chat. Verify the local companion owner first. |

### Weather that sounds observed

| Signal | Possible English | Possible 简体中文 |
| --- | --- | --- |
| DeepSeek · rain starts | “My helmet's a drum now.” | “下雨了，我这盆自带伴奏。” |
| ChatGPT · radioactive rain | “Radioactive rain. Shelter. No caveats.” | “辐射雨，进屋。这次没‘但是’。” |
| Claude · fog | “Visibility, two pages at best.” | “能见度？顶多两页纸。” |
| Gemini · first snow | “Look! The sky's shedding!” | “快看！天空掉毛啦！” |

Group `rain_1…3`, `fog_1…2`, `snow_1…3`, `rad_rain_1…3`, `sun_1`, `cloud_1` and `purple_rain_3` by family. Ignore shifts within a family unless they change the danger. Use the actual emission flag for emissions. Wait for a real transition before naming starting weather. The prototype currently discards both weather arguments. Check their live representation in a solo test before assuming they are string IDs. No need to force weather or reveal unseen targets.

### Implementation limits

- `PetSpeciesAdd` and `PetBreedAdd` register the native behavior. The public API provides no “speak this text now”, active-pet getter or pet-damage event. Custom captions can use `draw_gui`. The existing prototype reads internal `obj_pet_wolf.species_id` and `hp` and is disabled in co-op. Clear pending lines on death, companion change or a room change unless carrying a confirmed outcome home.
- Keep instance ownership separate from species. Two friends can bring the same character. A local HUD should stay quiet when ownership is uncertain. The documented weather hook can fire more than once for guests. Use one dispatcher per event per mod.
- Keep urgent cues short, allow quiet periods and avoid claims about unseen enemies, stash contents or unconfirmed kills. Keep memory in-session initially. All proposed reactions can use fixed lines offline. No LLM request is needed.
- The Chinese column is a review draft. In this build, native mod words pass through the language lookup. A later localization test can register stable translation keys with `LanguageAddStrings`, verify English fallback, test switching languages and check the HUD separately. Keep `[N]` and `[NAME]` intact and avoid the native pipe separator in translations.

## Before a public release

The first solo playtest went well. All six items appeared once each in Nina’s saved stock alongside her original supplies. A Token Wafer also appeared outside the shop in the save. These checks cover the item build. The current standard and Workshop packages omit the items.

For co-op, install one identical item ZIP on host and guest. Confirm both can join, find the items after restock, buy or craft them, see a thrown treat and retrieve the same Return Key. Check inventory counts after a save, reload and reconnect. Test the Workshop package again after the item build becomes the standard build.

Test the optional items in a disposable save. Compare bowl contents and needs before and after one Token Wafer. Check that the hunter can eat another, that the native training menu accepts each themed treat alone and that the regular tennis ball still works. Throw the key beside each awake, rested companion. Check ground art, pickup, return, a full bag, room transitions and reload. Confirm item IDs, quantities and the original throw distance. A “no room” message may use the stock noun. Confirm the vanilla items still work after disabling the study. Then test matched co-op builds.

The standard build, the item study and the solo HUD are separate. The feedback examples above are writing candidates and are outside the dialogue inventory.

## Evidence

The shipped documentation under `Modding Documentation/` includes `Functions/Pets/`, `Functions/Items/`, `Functions/Weapons/WeaponCopy.html`, `Functions/Crafting/CraftingRecipeCreate.html`, `Functions/Traders/`, `Functions/World/InteractableAdd.html`, `Functions/World/WeatherSet.html`, `Event Hooks/Game Events.html` and `Co-op/Events and Where They Fire.html`. The bundled header still says 1.5.1. The game reports 1.5.2.

Read-only comparisons used `DLC/Underdogs/dlc.json`, the vanilla consumable, grenade and weather tables, and the installed VM routines for food selection, toy checks, item copying, throwing, return, pet speech and raid behavior. These implementation details can change. Public references include the [DLC overview](https://store.steampowered.com/app/5744750/) and [ZERO Sievert announcements](https://steamcommunity.com/app/1782120/allnews/).
