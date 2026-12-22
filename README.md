# Bunker Companions for ZERO Sievert

Adopt DeepSeek, ChatGPT, Claude or Gemini from Nina. Raise a companion in the bunker, take her on raids and find out what she thinks of the twelve forks in your backpack.

![DeepSeek in a steel bowl, ChatGPT with dragon horns, Claude with her ledger and Gemini with a star. Adults above, youths below.](design/comparison.png)

**[Subscribe on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958)** · [Manual ZIP v0.4.1](dist/Bunker-Companions-growth.zip) · [Sprite preview](Preview.html) · [Voice samples](design/voices/listening-reel.mp3) · [Credits](content/CREDITS.md)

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

Choose one installation method per player. For co-op, everyone needs the DLC and the same mod version enabled.

### Steam Workshop (recommended)

1. Close ZERO Sievert. If you previously installed the ZIP, move the `Bunker Companions` folder out of `ZERO Sievert/Mods/` first.
2. Open [Bunker Companions on Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3860904958), click **Subscribe** and wait for Steam to finish downloading.
3. Launch ZERO Sievert, open **Mods → Installed** and enable **Bunker Companions**. Visit Nina in the bunker to adopt a companion.

### Manual ZIP

1. Close the game. If you're switching from the Workshop, unsubscribe first.
2. Download and extract the [v0.4.1 ZIP](dist/Bunker-Companions-growth.zip). In Steam, choose **ZERO Sievert → Manage → Browse local files**.
3. Move any older manual copy out of `Mods/`, then copy the extracted `Bunker Companions` folder into `Mods/`. Check that `ZERO Sievert/Mods/Bunker Companions/meta.ini` exists.
4. Launch the game, enable **Bunker Companions** in **Mods → Installed** and visit Nina in the bunker.

## Release status

**v0.4.1 is live on Steam Workshop** and available as a manual ZIP. This release updates discovery tags, co-op metadata and credits. Gameplay, art and audio are unchanged from v0.4.0.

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

The build writes `dist/Bunker-Companions-growth.zip` and refreshes the offline preview. The Ogg Vorbis files are included. To change the voices, run `python3 tools/voice_study.py` with Python 3.10+ and FFmpeg, then rebuild. The standard build excludes the experimental solo HUD.

## Art, attribution and reuse

These pixel illustrations are fan re-creations by **fishy** based on [ZipZipPipe’s designs](https://www.pixiv.net/artworks/148186519). The DeepSeek maid draws on the whale 溟月 by [上善无形](https://space.bilibili.com/4456176). We redrew the outfits and props and created separate youth and adult animations for ZERO Sievert.

Our artwork contributions for all four companions are shared under [CC BY-NC-SA 4.0](LICENSE.md). See the [artist credits, references and changes](content/CREDITS.md) for the original creators’ terms and the license scope.

Unofficial, noncommercial fan project. No affiliation with CABO Studio, DeepSeek, OpenAI, Anthropic or Google.
