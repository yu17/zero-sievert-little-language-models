# Little Language Models for ZERO Sievert

Adopt DeepSeek, ChatGPT, Claude or Gemini from Nina. Raise a companion in the bunker, take her on raids and find out what she thinks of the twelve forks in your backpack.

![DeepSeek in a steel bowl, ChatGPT with dragon horns, Claude with her ledger and Gemini with a star. Adults above, youths below.](design/comparison.png)

**[Subscribe on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958)** · [Manual ZIP v0.4.1](dist/Bunker-Companions-growth.zip) · [Source on GitHub](https://github.com/yu17/zero-sievert-little-language-models) · [Sprite preview](Preview.html) · [Voice samples](design/voices/listening-reel.mp3) · [Credits](content/CREDITS.md)

**Requires** ZERO Sievert with Mod API 5 and [The Underdogs (and cats) DLC](https://store.steampowered.com/app/5744750/). English dialogue. Solo and co-op.

## Meet the companions

| Companion | In her own words | Speed | Prey pursuit |
| --- | --- | ---: | ---: |
| DeepSeek · whale with a steel bowl | “I can make the rice lighter.” | 0.85× | 25% |
| ChatGPT · protective dragon | “Ow! I said 'likely'.” | 1.00× | 55% |
| Claude · sharp-tongued quartermaster | “Twelve forks. Two people.” | 0.95× | 35% |
| Gemini · star cat and radio scout | “Next stop, everywhere!” | 1.20× | 70% |

Each companion starts young and stays in the bunker for **eight in-game days**. Adults can join raids. Switch companions at Nina’s Pet Register and take one along at a time. Speed is relative to the game's base setting. Pursuit is the chance to chase eligible small prey when Hunt mode allows it. It has no effect on attack damage.

The mod adds four species with 820 animation frames, 153 written English lines and 38 original nonverbal voice clips. The game chooses reactions to events such as spotting danger, getting hurt, eating or carrying too much. The mod runs locally without a language model, API key or network requests.

## Install

**Upgrading to v0.4.2?** The Workshop listing stays the same. The install folder is now `Little Language Models/` and the in-game mod ID is `fishy.littlelanguagemodels`. Back up your save first. Earlier mod data may not carry over, and older saves may report “Mods are off”. Move any earlier manual copy out of `Mods/` and enable only the new copy before loading.

Choose one installation method per player. For co-op, everyone needs the DLC and the same build enabled. Earlier v0.4.2 test ZIPs used a different mod ID. Replace them on both host and guest before testing.

### Steam Workshop (recommended)

1. Close ZERO Sievert. If you previously installed the ZIP, move the manually installed folder out of `ZERO Sievert/Mods/` first.
2. Open [Little Language Models on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958), click **Subscribe** and wait for Steam to finish downloading.
3. Launch ZERO Sievert and open **Mods → Installed**. Enable **Little Language Models** for v0.4.2. The published v0.4.1 entry still uses its original title. Visit Nina in the bunker to adopt a companion.

### Manual ZIP

1. Close the game. If you're switching from the Workshop, unsubscribe first.
2. Extract your ZIP. The v0.4.1 download above keeps its original folder and title. In Steam, choose **ZERO Sievert → Manage → Browse local files**.
3. Move any older manual copy out of `Mods/`, then copy the extracted mod folder into `Mods/`. For v0.4.2 the file should be at `ZERO Sievert/Mods/Little Language Models/meta.ini`.
4. Launch the game, enable the installed version in **Mods → Installed** and visit Nina in the bunker.

## Release status

**Little Language Models v0.4.2 is a release candidate.** Both ages have shorter arm reaches while running, and Gemini holds her hand closer during her star idle. The new items passed an initial solo playtest. Co-op verification and Workshop publication are pending.

In v0.4.2, buy a **Token Wafer** and a **Return Key** from Nina, or craft them at the workbench. On existing saves, check Nina’s stock after the next 07:00 restock. All four treats are intentionally edible. DeepSeek gets a Tuna Rice Ball, ChatGPT gets a Limit Reset Card, Claude gets a Book and Gemini gets a TPU. Any companion can enjoy any of them. See the [item sheet](design/kit.png) for the six recipes.

**v0.4.1 was released under the original title** on Steam Workshop and as a manual ZIP. This release updates discovery tags, co-op metadata and credits. Gameplay, art and audio are unchanged from v0.4.0.

Players confirmed basic co-op play with the manual v0.4.0 build. We haven't yet verified installation, updates or co-op play through the Workshop.

## Explore or build

Download the [sprite preview](Preview.html) or [voice player](design/voices/index.html) and open the HTML file locally. Both work offline. The preview includes animation studies, such as DeepSeek’s falling bowl, that are outside the standard mod.

| To edit | Start here |
| --- | --- |
| Pixel art and animation | [Adults](art/adult.rb), [youths](art/youth.rb), [poses](art/pose.rb), [timing](art/motion.rb) |
| Behavior and dialogue | [Species settings](content/characters.json), [written lines](content/words.json) |
| Sound | [Sound groups](content/voices.json), [synthesizer](tools/voice_study.py) |
| Packaging | [Build script](build.rb), [verification](tools/verify.py) |

From the project root, use Ruby 2.6 or newer, the `zip` command and Python 3.

```sh
ruby build.rb
python3 tools/verify.py --growth-only
```

The build uses [VERSION](VERSION) and writes `dist/Little-Language-Models-growth-<version>.zip` alongside the original v0.4.1 download. It refreshes the offline preview. Local development builds may be ahead of the published release. The Ogg Vorbis files are included. To change the voices, run `python3 tools/voice_study.py` with Python 3.10+ and FFmpeg, then rebuild.

### Review and test

- [Item sheet](design/kit.html) · [Pixel art](art/pantry.rb) · [Recipes and Nina’s stock](content/items.script) — Run `ruby tools/kit.rb` to refresh the HTML from the inventory grids.
- [Bilingual dialogue review](design/dialogue.html) · [CSV](design/dialogue.csv) — Current English, Simplified Chinese drafts and optional English edits. Open the HTML locally to filter by speaker or search for a trigger. After building, run `python3 tools/dialogue_review.py` to regenerate both files. The mod still uses the original English lines.
- [Food, play and situational dialogue](design/interactions.md) — The standard and Workshop builds include all six items. The experimental HUD remains separate. Use `ruby build.rb --items` and `python3 tools/verify.py --items` to reproduce the playtest package. Use the same ZIP on both machines for co-op tests.
- **Maintainer builds** — Manual ZIPs omit ownership metadata. Run `ruby build.rb --workshop-update "/path/to/author-mod-folder"` with the original author backup or the current owner installation. The tool checks the Workshop and author IDs against the private `workshop/owner-meta.ini` and stages a private ZIP for item `3860904958` with the current in-game mod ID. After installing the staged folder, run `python3 tools/workshop.py --check "/path/to/Mods/Little Language Models"` before using the game's uploader. Both commands leave the installation and Steam untouched.

## Art, attribution and reuse

These pixel illustrations are fan re-creations by **fishy** based on [ZipZipPipe’s designs](https://www.pixiv.net/artworks/148186519). The DeepSeek maid draws on the whale 溟月 by [上善无形](https://space.bilibili.com/4456176). We redrew the outfits and props and created separate youth and adult animations for ZERO Sievert.

Our artwork contributions for all four companions are shared under [CC BY-NC-SA 4.0](LICENSE.md). See the [artist credits, references and changes](content/CREDITS.md) for the original creators’ terms and the license scope.

Unofficial, noncommercial fan project. No affiliation with CABO Studio, DeepSeek, OpenAI, Anthropic or Google.
