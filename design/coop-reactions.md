# Little Language Models · Companion interactions for v0.4.3

**Implemented in the development build · live verification pending** · ZERO Sievert 1.5.2 · Steam build 27578822 · Mod API 5

The first time you cancel extraction, Claude observes “A bold interpretation of ‘stay’.” If you restart it, she says “Let’s finish this sentence.” Back in the bunker, ask her about the raid and she answers “Two attempts. One exit. Filed.” A normal save load never earns that line.

[Review all 136 additions](dialogue.html#new) · [English lines](../content/context.json) · [Events and presentation](../content/observations.script) · [Replay tests](../tools/test_commentary.js)

All reactions use fixed English lines. The review includes Simplified Chinese drafts. Voices, movement, combat, needs, items and progression stay with the existing game systems.

## Implemented scope

| Where | What happens | Behavior |
| --- | --- | --- |
| Bunker | Approach your awake companion and choose **Check in** | A small local picker offers **Supplies**, **Last raid** when available, and **Quiet / Talkative**. Keep normal petting, feeding and training available. |
| Bunker | Cook Token Wafers, make a treat or buy supplies from Nina | One remark after the menu closes. A matching treat takes priority over a generic purchase. Group a batch into one reaction. |
| Raid | Armor breaks, then the hunter recovers | Warn once. Recognize the repair only if the equipment checks agree. A heal can earn a different follow-up. |
| Raid | Conditions change | React to the first real transition into rain, fog, snow, radioactive rain or night. An emission takes priority. |
| Raid → bunker | Extraction starts, stops and restarts | Remember one interrupted countdown. A successful extraction can earn one personal callback in the bunker. |
| Co-op | A teammate goes down, then gets up | Your companion notices the downing. If that teammate gets up, she completes the thought. If you are the one revived, you hear the recovery line instead. |

### P0 · Local speaker and pacing

One local timer runs every 0.25 seconds of active play. It tracks the real companion, checks the HUD, updates the prompt and decides when to speak. The draw callback checks the speaker again and uses her adult idle portrait as a species icon for both ages. Existing overhead speech takes precedence. The game still controls whether a youth can enter a raid.

One caption lasts about three seconds. The supply breakdown stays for six. Ordinary comments wait 20 seconds between lines. Each automatic line appears at most once per scene, with a maximum of two friendly remarks per bunker visit. A single pending candidate expires or yields to more important events. Explicit questions, paired replies and urgent alerts can bypass the gap. **Quiet** affects automatic captions on this machine until **Talkative** or mod reload.

### P1 · Bunker, extraction and rescue

- The game's own proximity check displays **Check in** within 36 pixels of the idle pet. Selection rechecks the pet and the player. An unavailable picker leaves the native menu alone.
- Batch purchases and crafts wait at least 0.75 seconds, expire after 30 seconds, and prefer the companion’s themed gift. The two-wafer joke checks the total crafted in the batch.
- A retry needs a matching point and area. Further crossings suppress the two-attempt story. Only the local successful extraction event can transfer a story. The next bunker gives the companion eight active seconds to reappear.
- One teammate slot is followed for up to 60 active seconds. An unrelated revive cannot complete that exchange. The owner’s own revival has a separate reply. Only one story is offered on demand, with rescue ahead of retry and repair.

### P2 · Health, equipment and conditions

- Crossing from above 35% of maximum health to 35% or below can trigger a warning. Positive healing to at least 65% can earn a reply. Incidental regeneration without that earlier crossing stays quiet.
- Broken and repaired armor must have matching IDs, the same equipped item reference and a real increase from zero. An equipment change cancels the match. If the engine supplies a copy, the conservative check can skip the reply.
- Night starts at 21:00 and ends at 05:00. Initial night and emission state are silent. Weather events require known, distinct families and ignore repeated guest reports. Emissions take priority.

## Examples from the build

Each row below can be found under **Commentary** in the [text review](dialogue.html#Commentary).

| Moment | DeepSeek | ChatGPT | Claude | Gemini |
| --- | --- | --- | --- | --- |
| Craft exactly two Token Wafers | “Two wafers! So what's yours?” | “One each. Subject to negotiation.” | “Two portions. Count the whale twice.” | “One each! Race you to the crumbs!” |
| Buy her themed treat | “A rice ball! You remembered!” | “A reset! I was about to say goodbye.” | “A Book. Finally, a balanced meal.” | “A TPU! You got the crunchy kind!” |
| Teammate down | “I'll keep their seat warm. Go!” | “Someone's down. Check your cover.” | “One down. Paperwork can wait.” | “We’re one short! Come on!” |
| That teammate gets back up | “Good. Still cooking for everyone.” | “They're up. I'll take the good news.” | “Excellent. I hate incident reports.” | “Back in the race!” |
| Local player revived | “Hey. Eyes open. Dinner’s later.” | “You're up. Please stay that way.” | “You owe someone a drink.” | “There you are! Hi!” |

Private reactions can tell two sides of the same story. If a host with Claude revives a guest with Gemini, the host sees “Excellent. I hate incident reports.” The guest sees “There you are! Hi!” Neither line claims who performed the revive. The event identifies only the player who got back up.

### Check-in details

- **Supplies** counts Token Wafers and the Return Key in the hunter’s bag and stash separately. A count is useful even at zero. The caption includes both counts for both items. When there are no wafers, the speaker mentions the workbench. Never count the companion’s pack or food bowl from the hunter’s inventory.
- **Last raid** offers one remembered event from the most recent successful extraction. Prefer a rescue, a retry or a repaired armor incident, in that order. When there is no noteworthy story, omit the option. Store the event, not a transcript.
- **Quiet** mutes the additional automatic comments for that player until toggled back or the mod reloads. Manual replies and the game's normal danger sounds still work. No persistent setting is needed for the first version.
- Register one local prompt with `InteractableAdd` while a confirmed companion is nearby and idle. Refresh the same ID only after movement. Remove it when she leaves, sleeps, starts a trick or is swapped. Recheck the speaker on selection, handle `PickerOpen` returning false and leave the native menu alone. A fixed prompt can use the same checks. Test the interaction key and gamepad.

### How a few events turn into a conversation

| Event evidence | What to remember | What prevents a wrong line |
| --- | --- | --- |
| `craft_completed(item_id, quantity)` and `item_bought(item_id, quantity, trader_id)` | Final output, or an actual purchase from `ud_keeper`. Match `bc_token`, `bc_tuna_rice`, `bc_reset_card`, `bc_book`, `bc_tpu` and `bc_return_key`. | Never treat acquiring an item as feeding it. Use the two-wafer joke only for two. Avoid a second reaction from `item_acquired`. Drop stale comments if the player leaves the bunker. |
| `armor_broken`, `equipment_changed`, `item_repaired`, `EquipmentGet("armor")` | Broken armor type and whether it stayed equipped. ChatGPT might say “Armor's gone. Get behind me!” then “Protection restored. Mostly.” | Require the matching type, a real durability increase and positive equipped durability. Invalidate on swap. Type alone cannot identify one of two identical items. When uncertain, skip the follow-up. |
| `player_damaged`, `player_healed`, `PlayerGetMaxHP` | A single low-health crossing and later recovery. | Use post-hit HP. Ignore zero HP, routine regeneration ticks and minor changes. No “healed” line when armor alone was fixed. |
| `weather_changed`, `TimeGetHour()`, `EmissionIsActive()` | Last weather family, night flag and emission flag. | Seed current conditions silently. Guests can receive repeated changes. Group intensities such as `rain_1` to `rain_3`. Confirm payload types on both machines. An unknown type gets no specific forecast. |
| `extraction_started`, `extraction_cancelled`, `raid_extracted`, `enter_hub` | Whether this local countdown was interrupted and retried. Record the result on successful extraction only. | Opening inventory can cancel extraction. Avoid blaming the player for walking away. Allow one cancellation to answer the start line despite cooldown. Silence repeated crossings. A teammate’s extraction is not yours. |
| `coop_player_downed(slot,…)`, `coop_player_revived(slot)` | The affected slot for a short window, excluding the local slot for teammate reactions. | Pair by slot. A second downing must never complete the first pair. Discard on death, disconnect, extraction or session change. Do not infer the attacker, rescuer or location. |

**Across rooms.** Keep the summary for one immediate raid-to-bunker transition only. Store the local companion’s species and breed as consistency checks. After the bunker loads, allow time for her new instance to appear. A new object ID is expected. If she is absent, swapped, or identity is uncertain, discard personal recollections. Species and breed alone cannot distinguish two individuals of the same breed. Keep any ambiguous callback about the hunter’s confirmed result, without claiming the speaker witnessed it. Reset on a second hub entry, new raid, death, save reload, session change or mod unload. No save writes.

## Co-op implementation and limits

**Important finding.** In this installation, the bundled VM's `pet_wolf_spawn` creates `obj_pet_wolf` for the local companion. `pet_coop_step` reads that object to send updates. `pet_coop_on_message` creates a separate `obj_pet_puppet` for a teammate's copy. The local object has `species_id`, `breed`, `state` and `hp`. This is an observation about the current game build. Mod API 5 exposes species and breed registration but no documented getter for the active pet, or command to make a particular pet say a line.

1. **Prove the speaker first.** Check `GetInstanceOfObject("obj_pet_wolf")`, `InstanceExists` and the object type on the host and guest. Use the returned object’s index to check uniqueness via `ObjectGetAllInstances`. Reject a missing, ambiguous, downed or unrecognized pet. Never select a puppet, fall back to a teammate or guess from species alone. Recheck before drawing. Test two players with the same breed, a player with no pet, a vanilla pet and an adult left home.
2. **Use one local caption per player.** Keep the existing native overhead words. Render contextual lines with a small portrait and a single `draw_gui` caption on the owner's screen. Suppress extra text during menus, loading, death, spectating and native speech where detectable. Keep the existing `coop=required` identity and use matching builds. No custom network traffic, game-state changes, chat parsing or API keys.
3. **Route by event scope.** Crafting, purchases, local damage, armor breakage and extraction already belong to the player receiving the event. Downing and revival reach every machine. Use `CoopGetLocalSlot()` and `CoopGetPlayerState()` to distinguish roles and allow gameplay remarks only in the proper state. Weather needs per-machine deduplication. Use one event dispatcher. The single `enter_hub` dispatcher calls Nina’s stock refresh before handling the previous raid.
4. **Check the game-specific details.** The bundled game initializes `says` on the first companion step. The code waits for a positive `state_t` before using that list and also checks bark, howl and trick states. A version change to these fields, the weather payloads or the owner object needs a live check.

### Other ideas from the earlier review

| Idea | Decision for v0.4.3 |
| --- | --- |
| Claude counts forks | A good optional **Supplies** joke. Use the actual hunter bag count. Move “Twelve forks. Two people.” out of the random pet-heavy pool if we want that number to be factual. A full companion pack and a full hunter bag are separate. |
| Sleep and new furniture | Reserve these for a second pass. A completed sleep can produce a rare morning quip, and a confirmed module build can prompt a comment. Loading the bunker proves neither. |
| Pings and greetings | Favor rescues. A joining guest gets a join event for everyone already present. One generic greeting for each would crowd the screen. If we try pings, react only to a teammate's first ping after a quiet period and ignore its text. |
| Nicknames and preferences | Show the companion's species name and portrait unless a reliable display name is available. Treat associations are jokes, never evidence of an individual's favorite. |

### Next experiments, in order

1. **A real Return Key catch.** Look for the local companion entering `carry_ball` with a valid, non-remote ball whose `item_id` is `bc_return_key`. “Got it!” is fair on a confirmed catch. Only celebrate a successful return when separately verified. A throw can miss and the game may put a returned toy in the bag, companion pack or on the ground.
2. **Recognize a meal or song.** Observe `eat_bowl` plus `bowl_item`, or the transition to `dance` or `hate_song`. These are internal fields. A purchase, consumption by the hunter or the generic `crunch` sound cannot establish which pet ate what. Never overwrite individual preferences.
3. **A deliberate squad interaction.** A local command-wheel entry could request a check-in. If players later want friends to see an actual exchange, send only a short, rate-limited event ID on an opt-in mod channel. Do not broadcast automatic remarks.

Defer custom pathfinding or combat, automatic item use, new tricks, long-term memory and live LLM calls. Keep DeepSeek's falling-bowl portrait separate until local pet damage can be distinguished reliably from respawn and swaps.

## Verification

Run `ruby build.rb`, then `node tools/test_commentary.js` and `python3 tools/test_workshop.py`. The replay fixture translates the small Catspeak subset used in the packaged handlers to JavaScript, with a simulated Mod API. It exercises all 32 situations and checks the resulting draws. The Workshop tests use temporary profiles. Neither test runs the game.

## Live checks still pending

| Scenario | Pass condition |
| --- | --- |
| Solo, host and guest, including identical companions | Each screen attributes lines to the correct companion. Absent, unrecognized and vanilla pets are silent. Youths speak only in the bunker. |
| Craft, buy, swap, sleep, reload | One relevant reaction per action, no duplicate Nina stock, no late line from a previous speaker. A load is never a homecoming. |
| Two players down in succession, revive one, disconnect the other | Each follow-up matches the right slot. No stale reply on slot reuse, spectator chatter or chat traffic. |
| Extraction cancelled by inventory or movement, retry, success or death | One pair at most. Only successful local extraction leads to a summary. A teammate can still be in the raid. |
| Repeated weather changes, continuous healing, two matching armor items | No warning spam, wrong weather, false repairs, or chatter over menus. |
| Rejoin and ordinary co-op regression | Reset pending state. Verify vanilla fetch, training, pet register, trading, native speech, item counts and saves still behave normally. |

## Evidence

The [official ZERO Sievert announcements](https://steamcommunity.com/app/1782120/announcements/) cover the mod API extension and companion update. For callback scope and timing the primary references here are the installed **Modding Documentation** pages **Co-op → Events and Where They Fire**, **Co-op → UI Hooks**, **Event Hooks → Game Events**, **Mod API 5 → Pets and Pickers**, and the individual functions above. The bundled documentation header says 1.5.1. The local Steam build is 27578822. The object and state names come from read-only inspection of the bundled VM. They still need a live host-and-guest check.
