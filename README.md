# Little Language Models for ZERO Sievert

Adopt DeepSeek, ChatGPT, Claude or Gemini from Nina. Raise her in the bunker, play fetch and take her on raids. Each of the four has custom pixel art and animations as a youngster and as an adult.

![DeepSeek in a steel bowl, ChatGPT with dragon horns, Claude with her ledger and Gemini with a star. Adults above, youths below.](design/comparison.png)

**[Subscribe on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958)** · [Download manual ZIP v0.4.4](https://github.com/yu17/zero-sievert-little-language-models/raw/main/dist/Little-Language-Models-growth-v0.4.4.zip) · [Source on GitHub](https://github.com/yu17/zero-sievert-little-language-models) · [Sprite preview](Preview.html) · [Voice samples](design/voices/listening-reel.mp3) · [Credits](content/CREDITS.md)

**Requires** ZERO Sievert with Mod API 5. You need [The Underdogs (and cats) DLC](https://store.steampowered.com/app/5744750/) to adopt a companion. Supports solo and co-op.

**v0.4.4 is out.** Dialogue, check-ins and item text follow your game language. English, 简体中文 and 繁體中文 are supported. Other languages default to English.

## Meet the companions

| Companion | Animation | Treat | Speed | Prey pursuit |
| --- | --- | --- | ---: | ---: |
| DeepSeek · whale | Takes off her steel bowl and holds it out | Rice Ball | 0.85× | 25% |
| ChatGPT · protective dragon | Flares her wings on alert | Limit Reset Card | 1.00× | 55% |
| Claude · sharp-tongued quartermaster | Checks her ledger | Book | 0.95× | 35% |
| Gemini · star cat and radio scout | Hops after a floating star | TPU | 1.20× | 70% |

Each companion starts young and stays in the bunker for **eight in-game days**. Adults can join raids. Switch companions at Nina’s Pet Register and take one along at a time. Speed is relative to the game's base setting. Pursuit is the chance to chase eligible small prey when Hunt mode allows it. It has no effect on attack damage.

The four companions have 820 frames of pixel animation across both ages, plus GPU bed animations and 38 original nonverbal voice clips. They react to danger, injuries, treats and more. The mod runs locally without a language model, API key or network requests.

## Install

**Upgrading from a version older than v0.4.2?** The Workshop listing stays the same. The install folder is now `Little Language Models/` and the in-game mod ID is `fishy.littlelanguagemodels`. Back up your save first. Earlier mod data may not carry over, and older saves may report “Mods are off”. Move any earlier manual copy out of `Mods/` and enable only the new copy before loading.

Choose one installation method per player. For co-op, everyone must enable the same mod version. We recommend that everyone own the DLC. Workshop and manual installations of v0.4.4 can play together. Players can use different game languages.

### Steam Workshop (recommended)

1. Close ZERO Sievert. If you previously installed the ZIP, move the manually installed folder out of `ZERO Sievert/Mods/` first.
2. Open [Little Language Models on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958), click **Subscribe** and wait for Steam to finish downloading.
3. Launch ZERO Sievert and open **Mods → Installed**. Enable **Little Language Models**. Visit Nina in the bunker to adopt a companion.

### Manual ZIP

1. Close the game. If you're switching from the Workshop, unsubscribe first.
2. Extract the manual ZIP linked above. In Steam, choose **ZERO Sievert → Manage → Browse local files**.
3. Move any older manual copy out of `Mods/`, then copy the extracted mod folder into `Mods/`. Check for `ZERO Sievert/Mods/Little Language Models/meta.ini`.
4. Launch the game, enable **Little Language Models v0.4.4** in **Mods → Installed** and visit Nina in the bunker.

## Release status

**v0.4.4 is available on [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958) and as a [manual ZIP](dist/Little-Language-Models-growth-v0.4.4.zip).** Solo and co-op playtests passed. Both versions contain the same gameplay files.

[English release notes](releases/v0.4.4/release-notes-en.txt) · [简体中文更新日志](releases/v0.4.4/release-notes-zh-Hans.txt) · [繁體中文更新說明](releases/v0.4.4/release-notes-zh-Hant.txt)

- Added Simplified and Traditional Chinese and rewrote 176 English lines. Some jokes differ by language.
- Renamed **Token Wafer** to **Tokens** and **Tuna Rice Ball** to **Rice Ball**. Item IDs, prices, recipes and effects are unchanged. These renames preserve v0.4.3 saves.
- Switching languages refreshes item descriptions and clears active and queued commentary. Your **Quiet** setting and cooldowns carry over. If Nina’s adoption title stays in the previous language, restart the game.

### In the bunker

The [GPU bed](design/bed-studies/gpu-bed.gif) has two spinning fans. Adults and youths curl up on their folded arms for a nap. On the GPU they hover above the fans, with “Zzz” higher overhead. DeepSeek’s steel bowl drops on the side she faces, bounces once and stays on the floor until she wakes. [Digital Poop](design/digital/digital-poop.gif) replaces the two cleanup sprites for all four companions at both ages. Switching to a regular pet restores the original artwork.

Buy all six items from Nina or [craft them at the basic workbench](design/kit.html). Nina restocks at 07:00.

- **Food** · One Dog Food and one Tuna Cat Food make two **Tokens**. Put them in the food bowl for any companion.
- **Extras** · One Scrap Material and one Relay make a **Return Key**. Throw it for a game of fetch.
- Any companion can eat all four treats, including Claude’s **Book** and Gemini’s **TPU**. See the [price and nutrition comparison](design/item-balance.md) for details.

Choose **Check in** in the bunker to count Tokens and Return Keys in your bag and stash, ask about the last raid when available or switch between **Quiet** and **Talkative**. In co-op, only the owner sees these replies and extra remarks. See [dialogue triggers](design/dialogue-pacing.md), [co-op behavior](design/coop-reactions.md) and the [three-language text review](design/dialogue.html#new).

### Previous releases

- [**v0.4.3**](releases/v0.4.3/release-notes-en.txt) added the GPU bed, Digital Poop, check-ins and situational remarks, and rebalanced all six items.
- **v0.4.2** added six items and shortened each companion’s reach when running, plus Gemini’s reach during her star idle.
- **v0.4.1** shipped under the original title and updated discovery tags, co-op metadata and credits.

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

The build uses [VERSION](VERSION) and writes `dist/Little-Language-Models-growth-<version>.zip` without any Workshop ownership fields. It verifies this package and regenerates the sprite preview, item sheet, text review and CSV. Local development builds may be ahead of the published release. Run `node tools/test_commentary.js` with Node.js 18+ after building to replay the packaged event handlers against simulated game events. This covers ordering, attribution and cooldowns. In-game testing is still needed for the Catspeak runtime and UI. The Ogg Vorbis files are included. To change the voices, run `python3 tools/voice_study.py` with Python 3.10+ and FFmpeg, then rebuild.

### Editing translations

The build combines the English [native lines](content/words.json), [situational lines](content/context.json) and [supplementary strings](content/lang/english.csv) with [Simplified Chinese](content/review-zh-Hans.json) and [Traditional Chinese](content/review-zh-Hant.json). The [check-in menu](content/checkin.json) uses English, Simplified, Traditional order. The Traditional edition started from OpenCC 1.2.0 with the Taiwan phrase dictionary (s2twp) and received manual edits. Edit it directly to preserve those choices. OpenCC is unnecessary at build time or during play.

Keep the same IDs and placeholders across languages. The game selects native speech variants. Local commentary uses Translate when a caption appears. A language change clears composed text and refreshes item descriptions. Check the adoption title again after reloading the mod since it is resolved at registration. [Meme attributions](content/review-memes.json) are review-only and become pending after a wording change.

### Review and test

- [Item sheet](design/kit.html) · [Pixel art](art/pantry.rb) · [Recipes and Nina’s stock](content/items.script) — Run `ruby tools/kit.rb` to refresh just the sheet from the inventory grids and localized item names.
- [Text review](design/dialogue.html) · [CSV](design/dialogue.csv) — Download both files together and open the HTML locally. Filter by companion, trigger, meme origin, Revision v2 edits or Traditional Chinese adaptations. Use [Over 42](design/dialogue.html#long) to review the four longer English lines.
- [Food, play and situational dialogue](design/interactions.md) — The manual and Workshop builds share all gameplay files. See [local reactions and co-op checks](design/coop-reactions.md) for the v0.4.4 behavior.
- [Localization sources](tools/localization.py) — The v0.4.4 build registers 318 strings per language, including 153 native speech and status lines, 128 situational remarks, eight check-in labels, 12 item strings, four adoption titles and 13 diagnostics. Other language settings use the game's English fallback. Static mod metadata and the missing-API warning stay in English. Names and saved nicknames are unchanged.

The v0.4.4 Workshop descriptions are available in [English](releases/v0.4.4/description-en.txt), [简体中文](releases/v0.4.4/description-zh-Hans.txt) and [繁體中文](releases/v0.4.4/description-zh-Hant.txt).

### Maintainer testing

Run `ruby build.rb` for the manual ZIP. When the build is ready for testing, close ZERO Sievert and run `python3 tools/prepare_testing.py` on the author’s Mac. This checks the installed owner against the original private `workshop/owner-meta.ini`, installs the same files with the original Steam IDs for item `3860904958`, and verifies the result. There is no intermediate test ZIP or upload.

**This replaces save slot 3.** After installation, the script saves private, verified copies of slot 2 and the outgoing slot 3 under `private-saves/`, then makes slot 3 an independent copy of slot 2. Use **Load Game → slot 3**. To check the installation without touching saves, run `python3 tools/workshop.py --check "/path/to/Mods/Little Language Models"`. Publish through the in-game uploader only after testing.

## Art, attribution and reuse

These pixel illustrations are fan re-creations by **fishy** based on [ZipZipPipe’s designs](https://www.pixiv.net/artworks/148186519). The DeepSeek maid draws on the whale 溟月 by [上善无形](https://space.bilibili.com/4456176). We redrew the outfits and props and created separate youth and adult animations for ZERO Sievert.

Our artwork contributions for all four companions are shared under [CC BY-NC-SA 4.0](LICENSE.md). See the [artist credits, references and changes](content/CREDITS.md) for the original creators’ terms and the license scope.

Unofficial, noncommercial fan project. No affiliation with CABO Studio, DeepSeek, OpenAI, Anthropic or Google.
