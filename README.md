# Little Language Models for ZERO Sievert

Adopt DeepSeek, ChatGPT, Claude or Gemini from Nina. Raise a companion in the bunker, take her on raids and find out what she thinks of the twelve forks in your backpack.

![DeepSeek in a steel bowl, ChatGPT with dragon horns, Claude with her ledger and Gemini with a star. Adults above, youths below.](design/comparison.png)

**[Subscribe on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958)** · [Manual ZIP v0.4.2](dist/Little-Language-Models-growth-v0.4.2.zip) · [Source on GitHub](https://github.com/yu17/zero-sievert-little-language-models) · [Sprite preview](Preview.html) · [Voice samples](design/voices/listening-reel.mp3) · [Credits](content/CREDITS.md)

**Requires** ZERO Sievert with Mod API 5 and [The Underdogs (and cats) DLC](https://store.steampowered.com/app/5744750/). English dialogue. Solo and co-op.

## Meet the companions

| Companion | In her own words | Speed | Prey pursuit |
| --- | --- | ---: | ---: |
| DeepSeek · whale with a steel bowl | “I can make the rice balls lighter.” | 0.85× | 25% |
| ChatGPT · protective dragon | “Ow! I said 'likely'.” | 1.00× | 55% |
| Claude · sharp-tongued quartermaster | “Twelve forks. Two people.” | 0.95× | 35% |
| Gemini · star cat and radio scout | “Next stop, everywhere!” | 1.20× | 70% |

Each companion starts young and stays in the bunker for **eight in-game days**. Adults can join raids. Switch companions at Nina’s Pet Register and take one along at a time. Speed is relative to the game's base setting. Pursuit is the chance to chase eligible small prey when Hunt mode allows it. It has no effect on attack damage.

The mod adds four species with 820 animation frames, 153 written English lines and 38 original nonverbal voice clips. The game chooses reactions to events such as spotting danger, getting hurt, eating or carrying too much. The mod runs locally without a language model, API key or network requests.

## Install

**Upgrading to v0.4.2?** The Workshop listing stays the same. The install folder is now `Little Language Models/` and the in-game mod ID is `fishy.littlelanguagemodels`. Back up your save first. Earlier mod data may not carry over, and older saves may report “Mods are off”. Move any earlier manual copy out of `Mods/` and enable only the new copy before loading.

Choose one installation method per player. For co-op, everyone needs the DLC and the same build enabled. When testing an upcoming version, use the matching manual ZIP for guests.

### Steam Workshop (recommended)

1. Close ZERO Sievert. If you previously installed the ZIP, move the manually installed folder out of `ZERO Sievert/Mods/` first.
2. Open [Little Language Models on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958), click **Subscribe** and wait for Steam to finish downloading.
3. Launch ZERO Sievert and open **Mods → Installed**. Enable **Little Language Models**. Visit Nina in the bunker to adopt a companion.

### Manual ZIP

1. Close the game. If you're switching from the Workshop, unsubscribe first.
2. Extract the manual ZIP linked above. In Steam, choose **ZERO Sievert → Manage → Browse local files**.
3. Move any older manual copy out of `Mods/`, then copy the extracted mod folder into `Mods/`. Check for `ZERO Sievert/Mods/Little Language Models/meta.ini`.
4. Launch the game, enable the installed version in **Mods → Installed** and visit Nina in the bunker.

## Release status

**v0.4.2 is on Steam Workshop.** Co-op playtesting passed before upload. The release adds six items and shortens each companion’s reach when running, plus Gemini’s reach during her star idle.

**v0.4.3 is in development.** In the bunker, approach your idle companion and choose **Check in**. Ask about supplies or a memorable last raid, or choose **Quiet** to mute extra comments until you select **Talkative** or reload the mod. She can notice a gift from Nina, an interrupted extraction, a rescue or a change of weather. Automatic lines float above your companion and fade near the cursor. Check-in replies keep the portrait panel. Both are visible only to the owner, including in co-op. The mod uses fixed English lines offline. Manual testing confirmed the picker, Quiet/Talkative controls and overhead text. Each of the seven shopping and crafting reactions can play once per bunker visit, with a 20-second gap between remarks.

In raids, companions can warn again after a fresh injury, armor damage, a squadmate going down or another emission. Each new change of weather, nightfall, extraction countdown or abort can trigger a line. Health warnings start at 35% or lower and need recovery to at least 65% before they can repeat, with 30 seconds between warnings. Armor warnings start at 75% or lower and reset at 85%. See [all 32 dialogue triggers and limits](design/dialogue-pacing.md) and [co-op behavior](design/coop-reactions.md).

The [GPU bed](design/bed-studies/gpu-bed.gif) has two spinning fans. Adults and youths curl up on their folded arms for a nap. On the GPU they hover above the fans, with “Zzz” higher overhead. DeepSeek’s steel bowl drops on the side she faces, bounces once and stays on the floor until she wakes. [Digital Poop](design/digital/digital-poop.gif) replaces the two cleanup sprites for all four companions at both ages. Switching to a regular pet restores the original artwork. The original bed animation test and Digital Poop worked in live play. The revised poses, bowl landing and sleep lettering still need a live check.

In the [v0.4.3 workbench recipes](design/kit.html), one Dog Food and one Tuna Cat Food make two Token Wafers. One Scrap Material and one Relay make a Return Key under **Extras**. See the [price and nutrition comparison](design/item-balance.md) for all six items. Nina’s stock quantities are unchanged.

The text now reflects the new food and toys. Claude’s Book has a dedicated English label to avoid a conflict with the game’s lowercase translation. The [bilingual text review](design/dialogue.html#new) includes the new lines and menu labels. Simplified Chinese remains a review draft.

In v0.4.2, buy a **Token Wafer** and a **Return Key** from Nina, or craft them at the workbench. On existing saves, check Nina’s stock after the next 07:00 restock. All four treats are intentionally edible. DeepSeek gets a Tuna Rice Ball, ChatGPT gets a Limit Reset Card, Claude gets a Book and Gemini gets a TPU. Any companion can enjoy any of them. See the [item sheet](design/kit.png) for the six recipes.

**v0.4.1 was released under the original title** on Steam Workshop and as a manual ZIP. This release updates discovery tags, co-op metadata and credits. Gameplay, art and audio are unchanged from v0.4.0.

## Explore or build

Download the [sprite preview](Preview.html) or [voice player](design/voices/index.html) and open the HTML file locally. Both work offline. The preview includes animation studies, such as DeepSeek’s separate damage reaction, that are outside the standard mod.

| To edit | Start here |
| --- | --- |
| Pixel art and animation | [Adults](art/adult.rb), [youths](art/youth.rb), [poses](art/pose.rb), [timing](art/motion.rb) |
| Bunker visuals | [Sleep poses](art/sleep.rb), [GPU bed and hovering](art/bed_sleep.rb), [Digital Poop](art/digital.rb), [local sprite handling](content/bunker.script), [frame reference](design/digital/six-frames.png) |
| Behavior and dialogue | [Species settings](content/characters.json), [native lines](content/words.json), [commentary](content/context.json), [check-in labels](content/checkin.json), [event handlers](content/observations.script) |
| Sound | [Sound groups](content/voices.json), [synthesizer](tools/voice_study.py) |
| Packaging | [Build script](build.rb), [verification](tools/verify.py) |

From the project root, use Ruby 2.6 or newer, the `zip` command and Python 3.

```sh
ruby build.rb
python3 tools/test_workshop.py
```

The build uses [VERSION](VERSION) and writes `dist/Little-Language-Models-growth-<version>.zip` without any Workshop ownership fields. It verifies this package and regenerates the sprite preview, text review and CSV. Local development builds may be ahead of the published release. Run `node tools/test_commentary.js` with Node.js 18+ after building to replay the packaged event handlers against simulated game events. This covers ordering, attribution and cooldowns. In-game testing is still needed for the Catspeak runtime and UI. The Ogg Vorbis files are included. To change the voices, run `python3 tools/voice_study.py` with Python 3.10+ and FFmpeg, then rebuild.

### Review and test

- [Item sheet](design/kit.html) · [Pixel art](art/pantry.rb) · [Recipes and Nina’s stock](content/items.script) — Run `ruby tools/kit.rb` to refresh the HTML from the inventory grids.
- [Text review](design/dialogue.html) · [CSV](design/dialogue.csv) — Download both files together and open the HTML locally. Filter by character, commentary, check-in, food and fetch, changed lines or speaker. Only the English text ships. Preview notes, proposals and optional English edits stay in the review. The offline view reads the packaged labels and tooltips on build.
- [Food, play and situational dialogue](design/interactions.md) — The manual and Workshop builds share all gameplay files. See [local reactions and live checks](design/coop-reactions.md) for the v0.4.3 behavior.
- [English item labels](content/lang/english.csv) — The game resolves “Book” through a built-in alias for a lowercase debug label. Registering a private descriptor avoids changing that label for other mods.

### Maintainer testing

Run `ruby build.rb` for the manual ZIP. When the build is ready for testing, close ZERO Sievert and run `python3 tools/prepare_testing.py` on the author’s Mac. This checks the installed owner against the original private `workshop/owner-meta.ini`, installs the same files with the original Steam IDs for item `3860904958`, and verifies the result. There is no intermediate test ZIP or upload.

**This replaces save slot 3.** After installation, the script saves private, verified copies of slot 2 and the outgoing slot 3 under `private-saves/`, then makes slot 3 an independent copy of slot 2. Use **Load Game → slot 3**. To check the installation without touching saves, run `python3 tools/workshop.py --check "/path/to/Mods/Little Language Models"`. Publish through the in-game uploader only after testing.

## Art, attribution and reuse

These pixel illustrations are fan re-creations by **fishy** based on [ZipZipPipe’s designs](https://www.pixiv.net/artworks/148186519). The DeepSeek maid draws on the whale 溟月 by [上善无形](https://space.bilibili.com/4456176). We redrew the outfits and props and created separate youth and adult animations for ZERO Sievert.

Our artwork contributions for all four companions are shared under [CC BY-NC-SA 4.0](LICENSE.md). See the [artist credits, references and changes](content/CREDITS.md) for the original creators’ terms and the license scope.

Unofficial, noncommercial fan project. No affiliation with CABO Studio, DeepSeek, OpenAI, Anthropic or Google.
