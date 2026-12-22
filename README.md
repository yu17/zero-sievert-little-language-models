# Bunker Companions · revision 04

[Open the interactive sprite preview](Preview.html) · [Compare behavior and audio](design/tuning.md) · [Audition the voices](design/voices/index.html) · [When the pets speak](design/behavior.md) · [Illustrated profiles](Bunker-Companions.pdf) · [Dialogue and API findings](design/dialogue.md) · [Design decisions and credits](design/characters.md)

Four separate species for Nina’s adoption screen in ZERO Sievert. Each has one breed, its own English words and independent adult and youth sprites. All builds need **Mod API 5 and the Underdogs (and cats!) DLC**.

**Current build · Growth v0.4.0** — The host reports that basic co-op functionality works with the manual install. Workshop distribution is still in preparation. See the [release checks, permissions and Workshop instructions](WORKSHOP.md).

![Adult row above the youth row. DeepSeek, ChatGPT, Claude and Gemini from left to right.](design/comparison.png)

## Co-op release · v0.4.0

The [manual co-op ZIP](dist/Bunker-Companions-v0.4.0-Coop.zip) contains [installation instructions](content/INSTALL-Coop.txt) and the standard Growth folder. Extract it and copy only `Bunker Companions` into `ZERO Sievert/Mods/`. Enable the same version on the host and each guest. Everyone uses their own save. The setup script below is for the original test machine only.

This release matches the installed host mod byte for byte. It has no Workshop ID, so guests need the ZIP. The co-op list compares displayed names and can miss differences between builds with the same name. Check that everyone uses the standard Growth release. The experimental HUD is for solo testing.

ZIP SHA-256 · `71bb337cee218bd6253e931c1e8a2b488374714c045b38d1331e6dcbbdb7055d`

## What to review in revision 04

* **New voices.** [Compare all 38 clips](design/voices/index.html) or [play the short reel](design/voices/listening-reel.mp3). Try an ordinary greeting, a quiet reaction when petted and an adult raid warning. Howl is unchanged.
* **Rebalanced pursuit.** DeepSeek 25%, ChatGPT 55%, Claude 35% and Gemini 70%. All four have a 1.0× voice multiplier. Their movement speeds are unchanged.
* **Alert** shows DeepSeek planting her feet, GPT opening a wing, Claude pointing and Gemini springing forward. **Howl** uses separate musical gestures for greetings and songs. **Bowl drop study** shows the injury experiment.
* **Roll over** defaults to the game’s 20-step sequence. Switch to **Raw strip** to inspect the eight separate cells. **Head tilt** moves the head slightly right. **Head shake** turns through center to the left and back.
* Both ages keep their own sprites. The hands and props sit lower. DeepSeek wears the wider [steel basin from the reference](gj-meme-1069.png). The illustrated profiles have also been updated.
* Read [the behavior report](design/behavior.md) for line selection, timing, combat and the optional observation triggers. [Nina’s hats and learned tricks](design/equipment.md) explains which parts the public API can change.

## Local test setup · Growth in slot 2

Use [Bunker Companions Growth v0.4](dist/Bunker-Companions-growth.zip). **For an existing Growth v0.3 installation**, close the game and run this from the project folder in Terminal.

```sh
python3 tools/prepare_test.py --update-mod
```

This verifies the old installation, keeps it in a separate `private-saves/previous-growth-*` backup folder, then installs the voiced build. It leaves save data, activation settings and Steam metadata alone. It stops for edited installations. To inspect without installing, add `--check`.

For **initial setup only**, `python3 tools/prepare_test.py` uses the private snapshot already prepared in this workspace. It verifies slot 1 against the snapshot and the local Steam cache, creates an independent slot 2, and installs the same mod in `Mods/Bunker Companions`. It refuses conflicting saves or mod files. The `--slot-only` option skips installation.

**Enable Bunker Companions in the Mods menu, then use Load Game and choose slot 2 explicitly.** The two cards initially have identical timestamps. Continue may load the original. Mod activation is shared across slots, so disable the mod before returning to slot 1. Steam Cloud may sync the new slot on startup. If a conflict appears, preserve both copies and check the slot and timestamps before resolving it.

The private snapshot holds a plain `save_shared_1.dat`, a staged `save_shared_2.dat`, a profile ZIP and `SHA256SUMS`. It is excluded from Git. Keep it out of mod packages and public uploads. For a recovery, the plain slot 1 file is the original. Close the game, preserve the current live file separately and restore only the intended save. The archive's Steam cache files are for comparison. Do not replace Steam's sync metadata.

### Package reference

| ZIP | What it does |
| --- | --- |
| [Growth](dist/Bunker-Companions-growth.zip) | **Selected test build.** Includes all four young and adult companions. Youths stay in the bunker for eight in-game days. 104 strips and 820 frames. |
| [Growth with experimental observations](dist/Bunker-Companions-growth-observations.zip) | Same art and growth, plus solo raid captions and an adult DeepSeek portrait that reacts to HP loss. Uses undocumented pet fields. Test separately. |
| [Adults](dist/Bunker-Companions-adults.zip) | Archived v0.3 package with previous tuning and DLC voices. Skip it for this test. |

All three are alternative builds of the same mod, with the same folder, mod ID and breed IDs. Keep **one** enabled. Each ZIP contains a `Bunker Companions/` folder with `meta.ini`, `icon.png`, `init.script`, the sprite assets and credits. None makes network requests. The separate project in `../zero-sievert-pets` was left unchanged.

### In-game regression checklist

The co-op report covers basic play. Individual checks below still need results recorded for each game build.

1. In slot 2, check the existing companion and stash before making changes. Ask Nina to adopt a pet. Look for four new species tabs. The registration functions can succeed even if the DLC is missing.
2. Adopt a youth. Check both facing directions, floor alignment, hands and the signature idle. Look for the growth countdown. Confirm the previous companion remains in Nina’s register, switch back and forth, then reload the test slot.
3. After eight in-game days, check the adult sprite and raid eligibility. Try available tricks as bond grows. Head shake and head tilt are reactions to requests.
4. Start with Normal Hunt mode to compare speeds and prey pursuit. Check warnings, incoming pet damage and pack weight. Only one pet travels at a time. A disabled mod or a co-op partner without it may show a dog or cat stand-in.
5. Test the experimental build only after the others. Confirm the HUD names the active companion, stays quiet without one, and shows the falling bowl only on DeepSeek's own HP loss. If it fails, return to the ordinary build. Look for registration failures under the game's save directory in `mod_logs/fishy.bunkercompanions.log`.

## Art and editing

The preview is a self-contained HTML file. It reads the actual exported PNG frames. Switch between the two ages, compare 1× native and enlarged sprites against three backgrounds, pause or step through a strip and audition the text. The preview lets you try any line with any pose. The game controls when a built-in line or pose fires.

* Edit [adult](art/adult.rb) and [youth](art/youth.rb) pixel layers, [poses](art/pose.rb), [gestures](art/gestures.rb), [head turns](art/turn.rb), [rolls](art/roll.rb), [basin art](art/basin.rb) and [animation timing](art/motion.rb). Each letter is one pixel. A dot is transparent. The compiler supplies a one-pixel outline.
* Edit [species and tuning](content/characters.json), [native words](content/words.json) or [optional captions](content/context.json). Caption columns follow the character order in the JSON. Keep IDs stable when revising a released build.
* Build from this folder using Ruby 2.6 or newer with its standard library and the `zip` command. Python 3 runs the read-only package checks. No downloaded dependencies or game data are needed.

```sh
ruby build.rb
ruby build.rb --observations
python3 tools/verify.py
```

The current Ogg Vorbis clips are included in the workspace. To change the synthesis or the [sound groups](content/voices.json), edit [voice_study.py](tools/voice_study.py), run `python3 tools/voice_study.py` with Python 3.10+ and FFmpeg, then rebuild the two Growth ZIPs. The voice generator also updates the offline player and MP3 reel. The game loads only the OGG files.

The builder updates the named ZIP, the comparison images, the bowl studies and `Preview.html`. `tools/verify.py` checks the PNG headers, chunk checksums, transparency, frame edges, strip dimensions, stage sizes, rollover silhouettes, head and body movement, script references and preview data. It also verifies sound IDs, Vorbis headers, tuning and the two Growth archives against the source files. The profile PDF is separate. To update it on this Mac, edit [the profile source](tools/profiles.swift) and run `swift tools/profiles.swift /private/tmp/bunker-profiles.png` with the sibling reference images present.

## Version notes

The local Steam manifest shows build 27578822. Its shipped documentation still says Game 1.5.1 and Mod API 5. The supplied update announcement adds companion selection and the Pet Register. The packages check the API version at runtime. They use Nina’s pet registration route. The independent `PickerOpen` screen is available without the DLC but leaves following, combat, persistence and other companion behavior to the mod.

The first [one-species proposal](design/history/01-proposal.pdf) is archived. It was superseded by the four-species decision on 21 December 2026. [Attribution and redistribution notes](content/CREDITS.md) travel in each ZIP.
