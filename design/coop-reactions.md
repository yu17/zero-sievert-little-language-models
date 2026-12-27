# Little Language Models · Companion interactions for v0.4.4

**v0.4.4 · mixed-language co-op test pending** · ZERO Sievert · Steam build 27653889 · Mod API 5

When you cancel your first extraction countdown, Claude asks “Interrupted—What should Claude do instead?” If you restart at the same exit, she asks “Resume previous extraction?” After a successful second attempt, ask her about the raid back in the bunker and she answers “One interruption. You know who you are.” A normal save load never earns that line.

[All 32 triggers and limits](dialogue-pacing.md) · [Review all 136 additions](dialogue.html#new) · [English lines](../content/context.json) · [Events and presentation](../content/observations.script) · [Replay tests](../tools/test_commentary.js)

Each player sees fixed remarks in their own game language, with English as the fallback. The two Chinese editions include region-specific phrasing. Voices, movement, combat, needs, items and progression stay with the existing game systems.

## Implemented scope

| Where | What happens | Behavior |
| --- | --- | --- |
| Bunker | Approach your awake companion and choose **Check in** | A small local picker offers **Supplies**, **Last raid** when available, and **Quiet / Talkative**. Keep normal petting, feeding and training available. |
| Bunker | Craft Tokens, make a treat or buy supplies from Nina | One remark after the menu closes. A matching treat takes priority over a generic purchase. Group a batch into one reaction. |
| Raid | Armor wears down or the hunter gets hurt | Each incident can earn a warning and its own recovery line. A new incident can trigger another exchange in the same raid. |
| Raid | Conditions change | React to each real change into rain, fog, snow, radioactive rain, fair weather or night. An emission takes priority. |
| Raid → bunker | Extraction starts, stops and restarts | Follow each local start and cancellation. A successful extraction can earn one personal callback in the bunker. |
| Co-op | A teammate goes down, then gets up | Your companion notices the downing. If that teammate gets up, she completes the thought. If you are the one revived, you hear the recovery line instead. |

### P0 · Local speaker and pacing

One local timer runs every 0.25 seconds of active play. It tracks the real companion, checks the HUD, updates the prompt and decides when to speak. The draw callback rechecks the speaker and promotes the next eligible line before drawing. Check-in replies use the portrait panel with the species’ adult idle icon for both ages. Automatic reactions appear above the local pet as outlined text that rises slightly and fades over three seconds. Native speech takes precedence. The game still controls whether a youth can enter a raid.

Camera coordinates are converted to the game’s 1920 × 1080 GUI space every draw. A caption fades as the mouse moves within 64 GUI pixels and disappears within 12. Gamepad play ignores the parked mouse. An offscreen or faded pet, insufficient room above her head, aiming, menus or hidden HUD suppress the text. There is no enemy scan or input capture.

- All seven purchase and crafting remarks can play in one visit. Each trigger gets one turn, with a shared 20-second gap between remarks.
- Check-ins bypass the limits. The supply breakdown lasts six seconds and other replies last three. **Quiet** mutes automatic remarks on this machine until **Talkative** or mod reload.
- Raids have no blanket cooldown. Higher priority lines replace the current one on the next eligible draw. One pending line can expire or give way to a higher priority event. A hit that crosses both health and armor thresholds favors health.

### P1 · Bunker, extraction and rescue

- The game's own proximity check displays **Check in** within 36 pixels of the idle pet. Selection rechecks the pet and the player. An unavailable picker leaves the native menu alone.
- Batch purchases and crafts wait at least 0.75 seconds, expire after 30 seconds, and prefer the companion’s themed gift. The two-Token joke checks the total crafted in the batch.
- Each real start and abort can speak. The special second attempt needs a matching point and area after the first cancellation. A third attempt returns to the regular wording and rules out the two-attempt story. Only the local successful extraction event can transfer a story. The next bunker gives the companion eight active seconds to reappear.
- One teammate slot is followed for up to 60 active seconds. An unrelated revive cannot complete that exchange. The owner’s own revival has a separate reply. Each new downing can start another exchange in the same raid. Only one story is offered on demand, with rescue ahead of retry and repair.

### P2 · Health, equipment and conditions

- A hit crossing from above 35% HP to 35% or below can earn a warning. Healing to 65% or higher ends that incident. Allow 30 active seconds between warning triggers. An incident starting inside that cooldown stays silent through recovery.
- Sample equipped armor every quarter second. Warn on a drop from above 75% to 75% or below. At 85% or higher a new incident becomes possible. Only a confirmed repair of the same worn armor earns a reply and a possible **Last raid** story. Starting with worn gear is silent but a subsequent repair can count. Swapping armor cancels the pair.
- In Steam build 27628304 the first armor icon appears below 70%, with further tiers below 50% and 35% (controller GUI draw and `ux_hud_wear_tier`). These are icon thresholds. The native `armor_broken` event waits for zero. The mod changes no durability or protection mechanics.
- Night starts at 21:00 and ends at 05:00. Initial night and emission state are silent. Weather events require known, distinct families and ignore repeated guest reports. Each new nightfall and each new weather incident can speak, even when the same conditions return. Each new emission can speak once and takes priority.

## Examples from the build

Each row below can be found under **Commentary** in the [text review](dialogue.html#Commentary).

| Moment | DeepSeek | ChatGPT | Claude | Gemini |
| --- | --- | --- | --- | --- |
| Craft exactly two Tokens | “Two Tokens! So what are you eating?” | “One for you, one for me!” | “Two Tokens. One session limit.” | “One each! Race you to the crumbs!” |
| Buy her themed treat | “A Rice Ball! You remembered!” | “A reset! I was about to say goodbye.” | “A Book. Finally, a balanced meal.” | “You got me a TPU! Extremely crunchy!” |
| Teammate down | “I'll hold their seat. Go!” | “Someone's down. Check your cover.” | “One down. Paperwork can wait.” | “We're one short! Come on!” |
| That teammate gets back up | “Good. Nobody's skipping dinner.” | “They're up! You're not just surviving—you're thriving!” | “Excellent. I hate incident reports.” | “Back in the race!” |
| Local player revived | “Eyes open! Not your funeral yet.” | “You're up. Please stay that way.” | “You owe someone a drink.” | “There you are! Hi!” |

Private reactions can tell two sides of the same story. If a host with Claude revives a guest with Gemini, the host sees “Excellent. I hate incident reports.” The guest sees “There you are! Hi!” Neither line claims who performed the revive. The event identifies only the player who got back up.

### Check-in details

- **Supplies** counts Tokens and the Return Key in the hunter’s bag and stash separately. A count is useful even at zero. The caption includes both counts for both items. When there are no Tokens, the speaker mentions the workbench. Never count the companion’s pack or food bowl from the hunter’s inventory.
- **Last raid** offers one remembered event from the most recent successful extraction. Prefer a rescue, a retry or a repaired armor incident, in that order. When there is no noteworthy story, omit the option. Store the event, not a transcript.
- **Quiet** mutes the additional automatic comments for that player until toggled back or the mod reloads. Manual replies and the game's normal danger sounds still work. No persistent setting is needed for the first version.
- Register one local prompt with `InteractableAdd` while a confirmed companion is nearby and idle. Refresh the same ID only after movement. Remove it when she leaves, sleeps, starts a trick or is swapped. Recheck the speaker on selection, handle `PickerOpen` returning false and leave the native menu alone. A fixed prompt can use the same checks. Test the interaction key and gamepad.

### How a few events turn into a conversation

| Event evidence | What to remember | What prevents a wrong line |
| --- | --- | --- |
| `craft_completed(item_id, quantity)` and `item_bought(item_id, quantity, trader_id)` | Final output, or an actual purchase from `ud_keeper`. Match `bc_token`, `bc_tuna_rice`, `bc_reset_card`, `bc_book`, `bc_tpu` and `bc_return_key`. | Never treat acquiring an item as feeding it. Use the two-Token joke only for two. Avoid a second reaction from `item_acquired`. Drop stale comments if the player leaves the bunker. |
| `EquipmentGet("armor")`, `equipment_changed`, `item_repaired` | Track the equipped item and its sampled durability. Claude can say “Your armor has filed a complaint.” then “Complaint resolved. For now.” | Require a real gain, matching item type, and a resulting condition that matches the equipped piece. If opening or closing inventory changes the item reference, require matching prior condition. Discard on swap. |
| `player_damaged`, `player_healed`, `PlayerGetMaxHP` | A single low-health crossing and later recovery. | Use post-hit HP. Ignore zero HP, routine regeneration ticks and minor changes. No “healed” line when armor alone was fixed. |
| `weather_changed`, `TimeGetHour()`, `EmissionIsActive()` | Last weather family, night flag and emission flag. | Seed current conditions silently. Guests can receive repeated changes. Group intensities such as `rain_1` to `rain_3`. Confirm payload types on both machines. An unknown type gets no specific forecast. |
| `extraction_started`, `extraction_cancelled`, `raid_extracted`, `enter_hub` | Whether this local countdown was interrupted and retried. Record the result on successful extraction only. | Opening inventory can cancel extraction. Avoid blaming the player for walking away. Match the active point and area, discard duplicate callbacks and allow repeated crossings. A teammate’s extraction is not yours. |
| `coop_player_downed(slot,…)`, `coop_player_revived(slot)` | The affected slot for a short window, excluding the local slot for teammate reactions. | Pair by slot. A second downing must never complete the first pair. Discard on death, disconnect, extraction or session change. Do not infer the attacker, rescuer or location. |

**Across rooms.** Keep the summary for one immediate raid-to-bunker transition only. Store the local companion’s species and breed as consistency checks. After the bunker loads, allow time for her new instance to appear. A new object ID is expected. If she is absent, swapped, or identity is uncertain, discard personal recollections. Species and breed alone cannot distinguish two individuals of the same breed. Keep any ambiguous callback about the hunter’s confirmed result, without claiming the speaker witnessed it. Reset on a second hub entry, new raid, death, save reload, session change or mod unload. No save writes.

## Co-op implementation and limits

**Important finding.** In this installation, the bundled VM's `pet_wolf_spawn` creates `obj_pet_wolf` for the local companion. `pet_coop_step` reads that object to send updates. `pet_coop_on_message` creates a separate `obj_pet_puppet` for a teammate's copy. The local object has `species_id`, `breed`, `state` and `hp`. This is an observation about the current game build. Mod API 5 exposes species and breed registration but no documented getter for the active pet, or command to make a particular pet say a line.

1. **Prove the speaker first.** Check `GetInstanceOfObject("obj_pet_wolf")`, `InstanceExists` and the object type on the host and guest. Use the returned object’s index to check uniqueness via `ObjectGetAllInstances`. Reject a missing, ambiguous, downed or unrecognized pet. Never select a puppet, fall back to a teammate or guess from species alone. Recheck before drawing. Test two players with the same breed, a player with no pet, a vanilla pet and an adult left home.
2. **Use one local caption per player.** Keep the existing native overhead words. Use `draw_gui` for both the overhead reactions and the check-in portrait on the owner’s screen. Suppress extra text during menus, loading, death, spectating and native speech where detectable. Keep the existing `coop=required` identity and use matching builds. No custom network traffic, game-state changes, chat parsing or API keys.
3. **Route by event scope.** Crafting, purchases, local damage, armor repairs and extraction already belong to the player receiving the event. Downing and revival reach every machine. Use `CoopGetLocalSlot()` and `CoopGetPlayerState()` to distinguish roles and allow gameplay remarks only in the proper state. Weather needs per-machine deduplication. Use one event dispatcher. The single `enter_hub` dispatcher calls Nina’s stock refresh before handling the previous raid.
4. **Check the game-specific details.** The bundled game initializes `says` on the first companion step. The code waits for a positive `state_t` before using that list and also checks bark, howl and trick states. A version change to these fields, the weather payloads or the owner object needs a live check.

### Other ideas from the earlier review

| Idea | Decision for v0.4.3 |
| --- | --- |
| Claude counts forks | A good optional **Supplies** joke. Use the actual hunter bag count. Move “Twelve forks. Two people.” out of the random pet-heavy pool if we want that number to be factual. A full companion pack and a full hunter bag are separate. |
| Sleep and new furniture | Reserve these for a second pass. A completed sleep can produce a rare morning quip, and a confirmed module build can prompt a comment. Loading the bunker proves neither. |
| Pings and greetings | Favor rescues. A joining guest gets a join event for everyone already present. One generic greeting for each would crowd the screen. If we try pings, react only to a teammate's first ping after a quiet period and ignore its text. |
| Nicknames and preferences | Show the companion's species name and portrait during check-ins. Treat associations are jokes, never evidence of an individual's favorite. |

### Next experiments, in order

1. **A real Return Key catch.** Look for the local companion entering `carry_ball` with a valid, non-remote ball whose `item_id` is `bc_return_key`. “Got it!” is fair on a confirmed catch. Only celebrate a successful return when separately verified. A throw can miss and the game may put a returned toy in the bag, companion pack or on the ground.
2. **Recognize a meal or song.** Observe `eat_bowl` plus `bowl_item`, or the transition to `dance` or `hate_song`. These are internal fields. A purchase, consumption by the hunter or the generic `crunch` sound cannot establish which pet ate what. Never overwrite individual preferences.
3. **A deliberate squad interaction.** A local command-wheel entry could request a check-in. If players later want friends to see an actual exchange, send only a short, rate-limited event ID on an opt-in mod channel. Do not broadcast automatic remarks.

Defer custom pathfinding or combat, automatic item use, new tricks, long-term memory and live LLM calls. Keep DeepSeek's falling-bowl portrait separate until local pet damage can be distinguished reliably from respawn and swaps.

## Verification

Run `ruby build.rb`, then `node tools/test_commentary.js` and `python3 tools/test_workshop.py`. The replay fixture translates the small Catspeak subset used in the packaged handlers to JavaScript, with a simulated Mod API. It exercises all 32 situations and checks the resulting draws. The Workshop tests use temporary profiles. Neither test runs the game.

## Live regression checklist

The author accepted the v0.4.3 co-op playtest. The scenarios below are repeatable checks for future builds.

| Scenario | Pass condition |
| --- | --- |
| English host and Chinese guest, then switch languages | Check native speech, counts, item names, tooltips and captions on both screens. Verify the other player’s language and Quiet setting stay independent. |
| Solo, host and guest, including identical companions | Each screen attributes lines to the correct companion. Absent, unrecognized and vanilla pets are silent. Youths speak only in the bunker. |
| Craft, buy, swap, sleep, reload | Allow three distinct remarks spaced 20 seconds apart. Repeating the same trigger after a swap should stay silent. Check for duplicate Nina stock and late lines from a previous speaker. A load is never a homecoming. |
| Two players down in succession, revive one, disconnect the other | Each follow-up matches the right slot. No stale reply on slot reuse, spectator chatter or chat traffic. |
| Extraction cancelled by inventory or movement, retry, success or death | One line per actual transition. Check a third attempt and a different exit. Only successful local extraction leads to a summary. A teammate can still be in the raid. |
| Two injuries, two armor repairs, two rescues or two emissions | A fresh incident can speak again. Chip damage, partial heals, spare repairs and duplicate callbacks stay quiet. |
| Cursor, camera motion, zoom, aiming, native speech | Overhead text follows the pet and fades near the pointer. A native call retires an interrupted line. Check the gap at both zoom levels. No extra portrait in raids. The check-in panel remains readable in the bunker. |
| Rejoin and ordinary co-op regression | Reset pending state. Verify vanilla fetch, training, pet register, trading, native speech, item counts and saves still behave normally. |

## Evidence

The [official ZERO Sievert announcements](https://steamcommunity.com/app/1782120/announcements/) cover the mod API extension and companion update. For callback scope and timing the primary references here are the installed **Modding Documentation** pages **Co-op → Events and Where They Fire**, **Co-op → UI Hooks**, **Event Hooks → Game Events**, **Mod API 5 → Pets and Pickers**, and the individual functions above. The bundled documentation header says 1.5.1. Initial research used Steam build 27578822. The latest speech placement check used 27653889. The object and state names come from read-only inspection of the bundled VM. Recheck them on host and guest after game updates.
