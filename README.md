# Bunker Companions · revision 03

[Open the interactive sprite preview](Preview.html) · [When the pets speak](design/behavior.md) · [Hats and skills](design/equipment.md) · [Illustrated profiles](Bunker-Companions.pdf) · [Dialogue and API findings](design/dialogue.md) · [Design decisions and credits](design/characters.md)

Four separate species for Nina’s adoption screen in ZERO Sievert. Each has one breed, its own English words and independent adult and youth sprites. All builds need **Mod API 5 and the Underdogs (and cats!) DLC**. Nothing has been installed. The packages have passed offline checks. The game has not been launched to test them.

![Adult row above the youth row. DeepSeek, ChatGPT, Claude and Gemini from left to right.](design/comparison.png)

## What to review in revision 03

* **Alert** shows DeepSeek planting her feet, GPT opening a wing, Claude pointing and Gemini springing forward. **Howl** uses separate musical gestures for greetings and songs. **Bowl drop study** shows the injury experiment.
* **Roll over** defaults to the game’s 20-step sequence. Switch to **Raw strip** to inspect the eight separate cells. **Head tilt** moves the head slightly right. **Head shake** turns through center to the left and back.
* Both ages keep their own sprites. The hands and props sit lower. DeepSeek wears the wider [steel basin from the reference](gj-meme-1069.png). The illustrated profiles have also been updated.
* Read [the behavior report](design/behavior.md) for line selection, timing, combat and the optional observation triggers. [Nina’s hats and learned tricks](design/equipment.md) explains which parts the public API can change.

## Which package to try

| ZIP | What it does |
| --- | --- |
| [Adults](dist/Bunker-Companions-adults.zip) | **First test.** Adopt adults immediately and try all four in raids. 52 strips and 410 frames. |
| [Growth](dist/Bunker-Companions-growth.zip) | Recommended for normal play once tested. Adds the younger versions and the game's growth period. Youths stay in the bunker. 104 strips and 820 frames. |
| [Growth with experimental observations](dist/Bunker-Companions-growth-observations.zip) | Same art and growth, plus solo raid captions and an adult DeepSeek portrait that reacts to HP loss. Uses undocumented pet fields. Test separately. |

All three are alternative builds of the same mod, with the same folder, mod ID and breed IDs. Keep **one** enabled. Each ZIP contains a `Bunker Companions/` folder with `meta.ini`, `icon.png`, `init.script`, the sprite assets and credits. None makes network requests. The separate project in `../zero-sievert-pets` was left unchanged.

### In-game test plan

1. On a test save, use the adult build first. Extract its folder under the game's `Mods/` folder, enable the mod and enter the bunker. Ask Nina to adopt a pet. Look for four new species tabs. The registration functions can succeed even if the DLC is missing.
2. Check both facing directions, floor alignment and clipping. Wait for each signature idle. Try sit, paw, roll over, play dead, head shake and head tilt. Confirm ordinary pet reactions, then adopt a second pet, switch at the Pet Register and reload.
3. Verify warnings, incoming pet damage, hunt behavior and pack weight in a raid. The prey parameter controls small-animal pursuit. The player still chooses Defensive, Normal or Aggressive for adult pets. Only one pet travels at a time.
4. Test growth on a fresh adoption. The game stores the breed ID in saves. Changing builds does not guarantee an existing adult will become a youth. The manual says a disabled mod or a co-op partner without it uses a dog or cat stand-in.
5. Test the experimental build only after the others. Confirm the HUD names the active companion, stays quiet without one, and shows the falling bowl only on DeepSeek's own HP loss. If it fails, return to the ordinary build. Look for registration failures under the game's save directory in `mod_logs/fishy.bunkercompanions.log`.

## Art and editing

The preview is a self-contained HTML file. It reads the actual exported PNG frames. Switch between the two ages, compare 1× native and enlarged sprites against three backgrounds, pause or step through a strip and audition the text. The preview lets you try any line with any pose. The game controls when a built-in line or pose fires.

* Edit [adult](art/adult.rb) and [youth](art/youth.rb) pixel layers, [poses](art/pose.rb), [gestures](art/gestures.rb), [head turns](art/turn.rb), [rolls](art/roll.rb), [basin art](art/basin.rb) and [animation timing](art/motion.rb). Each letter is one pixel. A dot is transparent. The compiler supplies a one-pixel outline.
* Edit [species and tuning](content/characters.json), [native words](content/words.json) or [optional captions](content/context.json). Caption columns follow the character order in the JSON. Keep IDs stable when revising a released build.
* Build from this folder using Ruby 2.6 or newer with its standard library and the `zip` command. Python 3 runs the read-only package checks. No downloaded dependencies or game data are needed.

```sh
ruby build.rb --adults
ruby build.rb
ruby build.rb --observations
python3 tools/verify.py
```

The builder updates the named ZIP, the comparison images, the bowl studies and `Preview.html`. `tools/verify.py` checks the PNG headers, chunk checksums, transparency, frame edges, strip dimensions, stage sizes, rollover silhouettes, head and body movement, script references and preview data in all three packages. The profile PDF is separate. To update it on this Mac, edit [the profile source](tools/profiles.swift) and run `swift tools/profiles.swift /private/tmp/bunker-profiles.png` with the sibling reference images present.

## Version notes

The local Steam manifest shows build 27578822. Its shipped documentation still says Game 1.5.1 and Mod API 5. The supplied update announcement adds companion selection and the Pet Register. The packages check the API version at runtime. They use Nina’s pet registration route. The independent `PickerOpen` screen is available without the DLC but leaves following, combat, persistence and other companion behavior to the mod.

The first [one-species proposal](design/history/01-proposal.pdf) is archived. It was superseded by the four-species decision on 21 December 2026. [Attribution and redistribution notes](content/CREDITS.md) travel in each ZIP.
