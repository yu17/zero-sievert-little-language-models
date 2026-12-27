# When companions speak · v0.4.3 and v0.4.4

All **32 situations** use the same rules for each companion. Each has a single authored line per character. The first 24 are automatic and the last eight are manual. The mod makes no random roll. The [text review](dialogue.html#Commentary) lists the wording and the [event handlers](../content/observations.script) implement the rules.

In v0.4.4 the meal is called **Tokens**. Trigger IDs still use `wafer`. Changing the language clears displayed and queued captions while preserving Quiet, the current raid and cooldowns.

**Wait** is how long a pending line can wait for an opening before it is dropped. It is separate from **cooldown**, the minimum time between triggers. Times are in seconds of active play on a quarter-second clock. Display lasts three seconds, or six for a supply count. Only bunker purchases and crafting share a cooldown. Low health has its own cooldown. Every other raid trigger follows the incident itself.

## Automatic bunker remarks · 7

All seven can play during the same visit. Each trigger can speak **once per bunker visit**, with **20 seconds between remarks**. Switching companions does not reset these limits. A blocked batch is discarded. A new visit or co-op session reset clears the limits.

| Trigger | Event | Wait | Priority |
| --- | --- | ---: | --- |
| `buy_treat`, `craft_treat` | Buy the active companion’s themed treat from Nina or craft it | 2 | Ambient |
| `craft_pair` | Craft exactly two Tokens in the batch | 2 | Ambient |
| `get_key` | Buy or craft a Return Key | 2 | Ambient |
| `buy_wafer`, `craft_wafer` | Buy Tokens or craft a different quantity | 2 | Ambient |
| `other_treat` | Buy or craft another companion’s treat | 2 | Ambient |

One batch produces at most one remark. The table gives the selection order, highest first. Only Nina’s completed sales and completed crafts count. The batch waits at least 0.75 seconds after its last relevant action for menus and speech to clear. It expires after 30 seconds. The two-second pending window begins when a remark is selected.

## Automatic raid remarks · 17

| Trigger | When it can speak again | Wait | Priority |
| --- | --- | ---: | --- |
| `player_damaged` | Hit crosses from above 35% HP to 35% or below. Heal to at least 65% to rearm. At least 30 seconds between accepted warnings. | 3 | Warning |
| `player_healed` | One recovery to at least 65% per accepted low-health warning. A warning blocked by cooldown also silences its recovery. | 6 | Reply |
| `armor_worn` | Same equipped armor drops from above 75% to 75% or below. Rearm at 85%. Equipping already worn gear is silent. | 3 | Warning |
| `armor_repaired` | Confirmed repair of the same worn armor to at least 85%. A gear swap clears the incident. | 6 | Reply |
| `ally_down` | One teammate on your team at a time. Ignore other downs until recovery, departure, death, extraction, spectating, slot reuse or 60 seconds. | 3 | Warning |
| `ally_revived` | That teammate gets up within the 60-second window. Each new tracked down can earn a reply. | 6 | Reply |
| `revived` | You get up within 60 seconds of your own down. Independent of the teammate window. | 4 | Warning |
| `rain`, `snow`, `fog`, `weather_changed` | Each new change into that family. Sun and cloud form one fair-weather family. | 4 | Ambient |
| `rad_rain` | Each new entry into radioactive rain | 4 | Warning |
| `night` | Each transition from day to night, dark from 21:00 through 04:59 | 3 | Ambient |
| `emission` | Each new emission. Cancels the current weather remark. | 4 | Emergency |
| `extraction_started` | Each new local countdown except the special second attempt | 2.5 | Reply |
| `extraction_cancelled` | Each abort of the active point and area, including inventory interruptions | 6 | Reply |
| `extraction_retry` | The second attempt at the same exit after cancelling the first. Later starts use the ordinary line. | 6 | Reply |

Starting at night or during an emission is silent. Only known changes between different weather families count. Duplicate reports and strength changes do nothing. During an emission, weather and nightfall changes are skipped. A new countdown, cancellation or weather family retires the previous caption for that event. Duplicate starts and unmatched aborts do nothing.

## Manual check-in replies · 8

All have **no cooldown**, an **eight-second wait** and the highest priority. Approach within 36 room pixels of your idle companion in the bunker. Selecting an answer clears earlier captions, pending lines and any shopping batch. These replies use the portrait panel.

| Trigger | Requirement |
| --- | --- |
| `supplies`, `supplies_stash`, `supplies_empty` | Tokens in the bag, only in the stash, or neither. Show actual Token and key counts for both locations. |
| `quiet`, `talkative` | Toggle extra remarks locally. Quiet persists until toggled back or the mod reloads. |
| `last_rescue`, `last_retry`, `last_armor` | One story per successful return, repeatable on demand. Rescue wins over a successful second attempt, then armor repair. The same breed must reappear within eight active seconds in the next bunker. A swap or reload clears it. |

## Why a line can be skipped

- One active caption and one waiting candidate per owner. Higher priority takes over on the next eligible draw, with a fresh timer and fade. Related state changes cancel the obsolete line immediately. Equal or lower unrelated priorities wait. A newer pending candidate can replace one of equal or lower priority. A pending health warning wins over simultaneous armor wear.
- Automatic lines require a living owner in the right room and one identifiable, awake local companion. Missing, sleeping or downed pets and room or session changes clear the exchange. Quiet mutes only automatic mod lines.
- Menus, a hidden HUD, aiming and native speech suppress drawing. The pet must be visible for overhead text. A line can time out near the screen edge or under the cursor. Mouse fade starts at 64 GUI pixels and is complete at 12. Gamepad input ignores the parked cursor.
- Native speech, barking, howling or a trick ends an active automatic caption. A newly queued line can still wait. The mod reserves 80 GUI pixels above the native anchor for the native 46-pixel rise, lettering and clearance. Its own line rises another 18 pixels and fades over the final 0.75 seconds. A nearby second speaker can still cross that space.
## When the game speaks independently

The game schedules the [153 standard strings](dialogue.html#Standard) independently. On Steam build 27653889, the game can draw up to four native words per companion at once for about 80 steps each. A successful hunt can enqueue both a catch line and a bark on the same step. Even **Quiet** can show that pair. The mod preserves the native queue and timers. It temporarily raises the sleep lettering on a local LLM in the bunker. See [native interactions](interactions.md) and [co-op checks](coop-reactions.md).


Some useful native timings for diagnosing a crowded screen are below. These are tied to AI states and voice events. They leave the bunker and health cooldowns unchanged.

| Native speech | Observed scheduling |
| --- | --- |
| Ordinary calls | Random 12–30 eligible idle seconds. A greeting, command, gift or successful fetch can also prompt a call. |
| Heavy pack | First prompt after about 2 seconds, then 6–11 eligible seconds while following or idle and still encumbered. |
| Warning and attack | A warning can call on entry and again at about 1.2 seconds on the bark path. The alternate growl path calls on entry. Attack barks can repeat at 0.8-second intervals in reach. |
| Pet hurt or fleeing | An accepted hit can cause a yelp. Fleeing can produce a whine immediately and every 1.6 seconds. Downed calls are concentrated in the first two seconds. |
| Hunting and sniffing | Pursuit begins with the hunt line. A miss or catch can produce another. Pointing at a sniff target can trigger a bark at about 1.2 seconds. |
| Eating, tricks, songs and other native actions | The corresponding action or animation controls the timing. No added mod limit applies. |

For a useful reproduction, select **Quiet**, then watch a hunt or fight. If the overlap remains, the mod’s automatic caption renderer is already silent. Repeat in **Talkative** and watch for the higher cream text returning after a native call. That old caption should now stay gone.
