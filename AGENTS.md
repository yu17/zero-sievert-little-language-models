# Little Language Models

## Release timing

Text review is one part of v0.4.3. Keep the v0.4.2 installation and all saves untouched until the full v0.4.3 scope is complete and ready for testing. Individual edits and review exports do not trigger installation.

## Builds ready for testing

- Use one gameplay build. Run `ruby build.rb` to generate the versioned manual ZIP and refresh the previews and bilingual review. Run `python3 tools/test_workshop.py`.
- When changes are ready to play, install the Workshop build directly over the previous local installation with `python3 tools/prepare_testing.py` on the author’s Mac. Wait for ZERO Sievert to close normally. This command preserves the verified Workshop item and author IDs, verifies the installation, backs up slot 2 and the outgoing slot 3, then overwrites slot 3 with a separate copy of slot 2. Do this for each ready build. Use slot 3 for tests. Leave slots 1 and 2 untouched.
- Share only the matching manual ZIP with co-op testers. Never create a separate playtest variant. Steam publication is a separate step for the owner.
- Keep saves, Steam ownership files and all cover illustration drafts local. Only released manual ZIPs belong in public Git history.

## Workshop copy

- Use the author's v0.4.4 [English description](releases/v0.4.4/description-en.txt), [简体中文简介](releases/v0.4.4/description-zh-Hans.txt), [English change notes](releases/v0.4.4/release-notes-en.txt) and [简体中文更新日志](releases/v0.4.4/release-notes-zh-Hans.txt) as style references for future updates. Match that concise developer voice in Traditional Chinese too.
- Keep the description evergreen. Lead with what the mod adds and its requirements, then use short BBCode lists for features and setup. Retain source and art credits. Put version-specific changes and upgrade notes in the changelog. Verify counts, triggers and localized item names against each build.
- Revisit dialogue quotes and a dedicated section on sleep animations after the gallery is finished.
