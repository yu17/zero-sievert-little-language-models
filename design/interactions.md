# Little Language Models · Food, play and situational dialogue

Companion research on Steam build 27578822 · Item balance checked on build 27628304 · Mod API 5

**Best demo sequence** — Offer DeepSeek a rice ball, watch her flip her basin, then play fetch with Gemini using the Return Key. In a raid, let a companion notice worn armor or the hunter stepping out of an extraction. The most convincing second line remembers the first event. The six items shipped in v0.4.2. The reactions shipped in v0.4.3. The v0.4.4 build adds Simplified and Traditional Chinese and revises the English lines.

[Three-language review](dialogue.html) · [Spreadsheet version](dialogue.csv) · [Published release](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958)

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

## Bunker visuals since v0.4.3

Use the [offline preview](../Preview.html) to compare **Ground nap** and **GPU bed**. The [twin-fan bed](bed-studies/gpu-bed.gif) appears while an LLM companion is active, including while the bed is empty or carried and while Quiet is on. Both ages [curl up with folded arms](../art/sleep.rb), with small shifts in the shoulders, cheek and tail or wing. The floor pose keeps the feet and hands planted. Above the fans the sleeper floats two pixels up and down. Bed commands and thought bubbles are unchanged.

On Steam build 27653889, the game uses sprite bounds to position sleepers and sets the bed’s speed to zero. The [bunker script](../content/bunker.script) uses a 26 × 15 GPU with the same (13, 7) origin. It advances one fan frame every 20 player steps. The [hover strips](../art/bed_sleep.rb) follow the original six-frame sleep loop at 3 fps. The companion keeps her position, animation key and frame. A taller transparent canvas moves the drawing origin. The hover requires a sleeping local companion with `in_bed` and a placed bed within five room pixels. Sleeping beside another pet can also set the flag, so proximity matters.

DeepSeek’s ground nap includes a small stationary basin. On a GPU bed the basin belongs to the bed artwork. The game smooths horizontal movement in `pet_wolf_face_move`. When its magnitude exceeds 0.35, the sign becomes `image_xscale`. The approach to the bed uses normal movement and sleep retains that facing. A mostly vertical approach can preserve the previous direction. The draw override reads the same scale as `pet_wolf_draw`. A negative scale selects the left bowl strip, with GPU anchor (28, 26) on its 41 × 34 canvas. The right strip uses (13, 26). Only the bowl and its shadow are mirrored. Seven groups of six frames pair each landing phase with every fan frame. The first half-second of the sleep state drives the drop and bounce. Then the basin rests on the floor by her head while she hovers. It disappears when she wakes. It has no collision, item or save data.

The game emits its own `zZz` and `ZzZ` words with `dy=4` and `rise=28`. During local bunker sleep, the script temporarily raises only these entries to 31 room pixels above the hovering sleeper’s origin or 11 for a ground nap. It preserves the original fade and timing. The offset remains in place through both GUI passes and is restored at the next step, room reset or unload.

Both sprite substitutions last only for world drawing. The GUI callback restores the original sprites and bed frame, with a fallback at the next step or unload. Each machine follows its own companion, so a teammate may see a different bed and the ordinary remote sleep pose.

The [red-headband workouts](bed-studies/training.gif) are a design study saved for later. DeepSeek does bowl squats, ChatGPT stretches her wings, Claude lifts books and Gemini does star jumps. Run `ruby design/bed-studies/render.rb` with FFmpeg to regenerate both GIFs. The workout poses and design files stay out of the game package.

[Digital Poop](digital/digital-poop.gif) uses [six frames](digital/six-frames.png) per size at 3 fps. The [generator](../art/digital.rb) writes the approved 11 × 15 and 13 × 18 cells directly into the build. The originals use bottom anchors at (5, 14) and (6, 17). Every quarter second of active play the mod checks the local owner and existing piles, including in Quiet mode. The game draws each loop independently. Selecting an ordinary pet restores the native two-frame sprites. No new piles, interaction prompts, counters, save fields or network events are created.

For live checks, call an adult and a youth to a moved bed. Check the sleep letters at different zoom levels. Watch DeepSeek’s basin land once and stay put for two hover loops. Pick up the bed, place it again, then wait for a ground nap. Try both pile sizes, change pets while a pile exists, and verify cleaning increments the active pet's counter once. Repeat with different companions on host and guest.

## Food, treats and toys are separate

The three dog-like species and cat-like Gemini inherit behavior through `like`. That field doesn't declare a diet. Neither registration function has a per-species menu of permitted food, toys, favorite items or new tricks. The stock bowl supports more than canned pet food. The observed path in this game build is as follows.

1. The bowl looks for an item's `pet_food` data first. Both canned pet foods specify 60 hunger, 5 fun and a happy reaction. The biscuit and cat treat specify 10 hunger, 2 fun and a happy reaction.
2. The DLC's separate `pet_food` table covers another 23 IDs including meat, fish, drinks, rotten food and chocolate. It is shared by pets. A "happy" base reaction can still meet an individual preference.
3. For other items, the game accepts a consumable with scrap type `food` and positive energy. The observed fallback is twice the energy, clamped to 5–40 hunger, with 0 base fun and a happy reaction. This makes a custom meal feasible using documented consumable functions. The preference pool can also consider eligible new food. Existing saved favorites are not forcibly changed.
4. Throwing and training check for a separate `pet_treat` record. The native trick reward routine searches the bag for an eligible treat and weighs its value. A Token that works in the bowl does not automatically count as a training reward. The co-op interaction with another player's pet has its own selection logic.
5. Fetch looks for `pet_toy` on the item. The stock tennis ball has 20 fun, 0.55 bounce and 0.7 friction. Tracking and return use the item ID. The display may still refer to a “ball” for a different shape. Simply creating a zero-damage throwable does not establish fetch behavior.

### Companion items

[v0.4.4 item sheet](kit.html) · [Item balance](item-balance.md) · [v0.4.2 PNG sheet](kit.png) · [Item definitions](../content/items.script) · [Pixel grids](../art/pantry.rb)

All four companions share **Tokens** as their meal and the **Return Key** as their fetch toy. The original tennis ball stays available. The game still rolls individual preferences. The v0.4.4 labels below use the same recipes and IDs as v0.4.3, when Tokens and Rice Ball were called Token Wafer and Tuna Rice Ball.

**Buy from Nina or craft immediately.** The mod registers Nina’s stock on bunker entry. Her next regular restock at 07:00 in-game has a base supply of eight Tokens, four of each treat and two Return Keys. The trader quantity setting can scale those numbers. Existing saves can retain the previous selection until the next restock. Close trade and sleep across 07:00 before checking both the food and general pages. The six workbench recipes require no module upgrades.

The game registers Nina (`ud_keeper`) after mod initialization. The `enter_hub` callback checks that she exists, removes only matching custom IDs from her restock list, then adds each available item once. This leaves cached offers and other traders alone. If Nina is unavailable, the recipes still work. Test both purchase and crafting, and check for duplicate stock after another bunker visit.

| Workbench | Item | Recipe | Intended behavior |
| --- | --- | --- | --- |
| Food | Tokens · Token | 1 Dog Food + 1 Tuna Cat Food → 2 Tokens | Each serving restores 4 hunter hunger and costs 3 hydration. The copied Dog Food record supplies 60 pet hunger and 5 fun before preferences. |
| Extras | Return Key · 回车键 · Enter 鍵 | Scrap material ×1 + Relay ×1 → 1 Return Key | A rubber keycap with a 190-unit maximum throw. Check that each companion brings the same key back. The tennis ball still has a 220-unit range. |
| Food | Rice Ball · 三角饭团 · 三角飯糰 | 1 pet biscuit → 1 Rice Ball | DeepSeek calls this a snack. She measures meals in basins. |
| Extras | Limit Reset Card · 额度重置卡 · 額度重置卡 | 1 paper + 2 scrap material → 1 Limit Reset Card | ChatGPT crossed out “Try again in 5 hours” and wrote “Now”. The printed reset is a joke. It has no effect on real accounts or gameplay timers. |
| Extras | Book · 书 · 書 | 1 paper + 1 nail → 1 Book | Daily nutrition for Claude. |
| Extras | TPU · TPU 芯片 · TPU 晶片 | 1 Cat Treat → 1 TPU | Gemini asked for chips. This is what she meant. |

**All four treats are edible by design.** Eating the Limit Reset Card, Book or TPU is part of the joke. Keep the eating and training interactions. These three items use material scrap, give the hunter zero energy and cost 1, 2 and 3 hydration respectively. Claude’s Book grants no skill points. The Rice Ball provides 4 hunger at a cost of 3 hydration, like a Pet Biscuit.

**Engine limits.** The wafer copies Dog Food to keep pet nutrition independent of hunter energy. Verify the bowl and both original cans in game. The API has no published setter for `pet_toy` or `pet_treat`. The mod uses Dog Food, the tennis ball, biscuit and cat treat as runtime templates through `WeaponCopy`. The documentation only promises weapon copies. Both treat templates include `pet_food` and `consumable` data. After a game update, check that the hunter's overrides apply only to the copies and that each treat can reward a trick. Verify throwing, fetch and same-item return independently.

## Make actions feel connected

Each language has **153** native strings. Of these, 133 are pet utterances, eight are spoken by the hunter and twelve are growth/status messages. The [event handlers](../content/observations.script) add **128** authored captions, 32 per companion, and eight shared check-in labels. The game still handles regular speech, growth, tricks and sounds. Only the owner sees automatic remarks above the companion and the portrait panel for check-ins.

| Setting | What to try |
| --- | --- |
| Bunker | Stand nearby while your companion is idle. Choose **Check in** for bag and stash counts, a **Last raid** story when available, or **Quiet** and **Talkative**. |
| Shopping and crafting | Buy a themed treat from Nina or craft a batch. The companion reacts once the menu closes. Making exactly two Tokens earns a special line. |
| Raid | Cancel and retry an extraction at the same point, recover after low health or repair equipped armor. Each new countdown and abort can speak. See the [full list of dialogue limits](dialogue-pacing.md). |
| Co-op | A squadmate’s recovery can complete the downing exchange. When you get back up, your own companion has a different line. |
| Return | A confirmed local extraction can carry a rescue, retry or repair story to the next bunker visit. |

See [the implementation and acceptance checks](coop-reactions.md) for live test cases and [the localized entries](dialogue.html#new) for the exact wording.

### Weather that sounds observed

| Signal | English | 简体中文 | 繁體中文 |
| --- | --- | --- | --- |
| DeepSeek · rain starts | “My helmet's a drum now.” | “我的盆响了，下雨了” | “我的盆響了，下雨了” |
| ChatGPT · radioactive rain | “Rad rain! Get indoors, now!” | “辐射雨！快进屋躲着！” | “輻射雨！快進屋躲著！” |
| Claude · fog | “Reminds me of the Golden Gate Bridge...” | “这雾让我想起了金门大桥……” | “這霧讓我想起了金門大橋……” |
| Gemini · first snow | “Who told Nano Banana to add snow?!” | “谁让纳米香蕉给天空加雪的！” | “誰讓奈米香蕉給天空加雪的！” |

The dispatcher groups different intensities of rain, fog, snow and radioactive rain. A change back to sun or clouds can earn a general weather line. Unknown weather and purple rain receive no specific forecast. Night and emissions use separate state transitions.

### Implementation limits

- The public API lacks an active companion getter. The local object and native speech list are internal details of this game version. Check ownership, speech suppression and the picker on both machines after game updates.
- The separate bowl drop study for a damage reaction stays in the art preview. Actual meal recognition, fetch returns, pings, new furniture, counting forks and live LLM calls remain future ideas.
- Verify that native words resolve to the selected language. Each item uses a private descriptor through `LanguageAddStrings`. This matters for the Book because the built-in alias `book` resolves to `spawn.page.book`. Check Nina’s list, the Extras recipe and the inventory tooltip. Leave other book labels alone. Keep `[N]` and `[NAME]` intact and avoid the native pipe separator in translations.

## Before a public release

The first solo playtest went well. All six items appeared once each in Nina’s saved stock alongside her original supplies. A Token Wafer also appeared outside the shop in the save. The v0.4.2 update passed co-op testing and was uploaded to the Workshop.

For co-op, the host tests the installed Workshop build and guests use the manual ZIP from the same build. Confirm both can join, find the items after restock, buy or craft them, see a thrown treat and retrieve the same Return Key. Check inventory counts after a save, reload and reconnect. Verify the subscribed Workshop copy after publication.

Test the items in a disposable save. Compare bowl contents and needs before and after one serving of Tokens. Check that the hunter can eat another, that the native training menu accepts each themed treat alone and that the regular tennis ball still works. Throw the key beside each awake, rested companion. Check ground art, pickup, return, a full bag, room transitions and reload. Confirm item IDs, quantities and the original throw distance. A “no room” message may use the stock noun. Confirm the vanilla items still work after disabling the study. Then test matched co-op builds.

The remaining fork joke is listed under **Proposals** in the review. It is excluded from the build.

## Evidence

The shipped documentation under `Modding Documentation/` includes `Functions/Pets/`, `Functions/Items/`, `Functions/Weapons/WeaponCopy.html`, `Functions/Crafting/CraftingRecipeCreate.html`, `Functions/Traders/`, `Functions/World/InteractableAdd.html`, `Functions/World/WeatherSet.html`, `Event Hooks/Game Events.html` and `Co-op/Events and Where They Fire.html`. The bundled header still says 1.5.1. The game reports 1.5.2.

Read-only comparisons used `DLC/Underdogs/dlc.json`, the vanilla consumable, grenade and weather tables, and the installed VM routines for food selection, toy checks, item copying, throwing, return, pet speech and raid behavior. These implementation details can change. Public references include the [DLC overview](https://store.steampowered.com/app/5744750/) and [ZERO Sievert announcements](https://steamcommunity.com/app/1782120/allnews/).
