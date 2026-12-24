# Little Language Models

## Release timing

Text review is one part of v0.4.3. Keep the v0.4.2 installation and all saves untouched until the full v0.4.3 scope is complete and ready for testing. Individual edits and review exports do not trigger installation.

## Builds ready for testing

- Use one gameplay build. Run `ruby build.rb` to generate the versioned manual ZIP and refresh the previews and bilingual review. Run `python3 tools/test_workshop.py`.
- When changes are ready to play, install the Workshop build directly over the previous local installation with `python3 tools/prepare_testing.py` on the author’s Mac. Wait for ZERO Sievert to close normally. This command preserves the verified Workshop item and author IDs, verifies the installation, backs up slot 2 and the outgoing slot 3, then overwrites slot 3 with a separate copy of slot 2. Do this for each ready build. Use slot 3 for tests. Leave slots 1 and 2 untouched.
- Share only the matching manual ZIP with co-op testers. Never create a separate playtest variant. Steam publication is a separate step for the owner.
- Keep saves, Steam ownership files and all cover illustration drafts local. Only released manual ZIPs belong in public Git history.
