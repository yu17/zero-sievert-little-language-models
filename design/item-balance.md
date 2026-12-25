# Little Language Models · Item balance for v0.4.3

The [v0.4.3 settings](#v043-settings) use the same restock quantities as v0.4.2. The original comparison uses ZERO Sievert Steam build 27628304. The Return Key recipe was revised on build 27653889.

## Before the balance update

Prices are base values in roubles. Input cost is the sum of the ingredients' base values divided by output quantity. It measures what goes into a recipe. Actual sales, the value of scavenged materials and the effects of cooking skills can differ. Hunter columns show hunger restored and hydration restored per item. Negative hydration makes the hunter thirstier.

| Item | Price | Recipe → yield | Cost each | Hunter hunger / hydration | Pet hunger / fun in bowl | kg each | Stack | Nina |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Token Wafer | 600 | MRE → 2 | 750 | +20 / −2 | +40 / 0 | 0.50 | 4 | 8 |
| Tuna Rice Ball | 150 | Pet Biscuit → 1 | 150 | +4 / −3 | +10 / +2 | 0.05 | 10 | 4 |
| Limit Reset Card | 100 | Paper → 1 | 130 | 0 / 0 | +10 / +2 | 0.01 | 10 | 4 |
| Book | 200 | Paper + Duct Tape → 1 | 210 | 0 / 0 | +10 / +2 | 0.25 | 10 | 4 |
| TPU | 200 | Relay → 1 | 220 | 0 / 0 | +10 / +2 | 0.05 | 10 | 4 |
| Return Key | 200 | Scrap Material + Rags → 1 | 90 | Inedible | +20 fun from fetch | 0.12 | 1 | 2 |

- All five edible items have zero base fatigue and radiation effects. The four treats inherit 2 hearts, a 24–170 throw range and zero damage. Bowl effects are given before individual preferences. The Return Key inherits zero damage, 0.55 bounce and 0.7 friction. Its throw range is 24–190.
- The wafer and rice ball use the Food tab. All others use Extras. Recipes require no module upgrades. Nina's numbers are per base restock, before settings or existing cached offers.
- Two wafers provide the MRE's full 40 hunger, with −4 hydration instead of +20. Eight shop wafers restore 160 hunger. One stack of four restores 80. The wafer also costs five times as much as Dog Food while feeding the pet less.
- The Return Key gains 110 in listed value through crafting. That gap alone does not establish a cash profit after trade modifiers.

## Vanilla reference

| Item | Price | Hunter hunger / hydration | Pet hunger / fun | kg | Stack | Nina |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dog Food | 120 | +10 / −2 | +60 / +5 | 0.50 | 4 | 4 |
| Tuna Cat Food | 140 | +10 / −3 | +60 / +5 | 0.50 | 4 | 4 |
| Pet Biscuit or Cat Treat | 150 each | +4 / −3 | +10 / +2 | 0.05 | 10 | 10 each |
| Tennis Ball | 400 | Inedible | +20 fun from fetch | 0.06 | 1 | 2 |
| Crackers | 80 | +7 / −2 | +14 / 0 | 0.25 | 1 | — |
| Bread | 100 | +10 / −3 | +20 / 0 | 0.30 | 1 | — |
| Canned Beans | 150 | +13 / +10 | +26 / 0 | 0.20 | 1 | — |
| MRE | 1,500 | +40 / +20 | +40 / 0 | 1.00 | 1 | — |

The two pet cans also restore 1 fatigue each. The Tennis Ball throws 24–220. The ordinary food bowl values above are calculated from the current game's fallback rule.

## v0.4.3 settings

The six IDs, workbench tabs, two-wafer output, four edible treats, artwork, stack limits and throw physics are unchanged. The card now weighs 0.05 kg to match the stock training treats. All other weights stay the same.

| Item | Price | Ingredients → yield | Input calculation | Hunter hunger / hydration | Pet hunger / fun | Nina |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| Token Wafer | 130 | Dog Food + Tuna Cat Food → 2 | (120 + 140) / 2 | +4 / −3 | +60 / +5 | 8 |
| Tuna Rice Ball | 150 | Pet Biscuit → 1 | 150 | +4 / −3 | +10 / +2 | 4 |
| Limit Reset Card | 150 | Paper + 2 Scrap Material → 1 | 130 + 2 × 10 | 0 / −1 | +10 / +2 | 4 |
| Book | 150 | Paper + Nail → 1 | 130 + 20 | 0 / −2 | +10 / +2 | 4 |
| TPU | 150 | Cat Treat → 1 | 150 | 0 / −3 | +10 / +2 | 4 |
| Return Key | 90 | Scrap Material + Relay → 1 | 10 + 220 | Inedible | +20 fun from fetch | 2 |

- The wafer recipe preserves two meals, 1 kg of weight, 120 total pet hunger and 10 fun. It also keeps the two-wafer crafting joke. The hunter gets 8 hunger from the pair, below a single loaf of bread. Fatigue and radiation are explicitly zero on the copy.
- Uniform treat pricing keeps training cost independent of personality. Scrap makes the card, a nail binds the book and Gemini gets a crunchy cat treat. The three nonfood jokes cost a little water. None grants a skill, health, stamina or account benefit.
- The reusable key stays heavier and shorter-ranged than the stock ball. Rags (破布) has a barter definition but no other explicit crafting or loot reference in the checked game data. A Relay (继电器) can be looted. The new inputs total 230 in base value, so Nina’s 90-rouble key is cheaper.
- Nina keeps 8 wafers, 4 of each treat and 2 Return Keys per base restock. Total hunter hunger restored by a full batch of the six custom items falls from 176 to 48. Their total base value falls from 7,800 to 3,620 roubles.

## In-game checks

The previous wafer used the fallback of twice the hunter energy, clamped to 5–40, with zero fun. With the new hunter stats, that fallback would give pets only 8 hunger. The wafer now copies Dog Food's separate pet-food record and retains its own hunter stats, artwork and eating animation. The game documents `WeaponCopy` for weapons. Copying a canned meal needs a live check, even though the same routine works for throwable treats.

1. Compare bought and crafted wafers against both original cans with the same player skills. Check hunger, hydration, fatigue, item weight and stack merging.
2. Verify that the bowl recognizes the wafer as a meal, that one portion gives the expected pet benefit before preferences, and that vanilla cans retain their original effects.
3. Confirm that the four treats still work for training and eating. Check the hydration penalties, Nina's next restock, the workbench quantities, the two-wafer line, throw and return, and a co-op trade or reload.

## Evidence

The installed mod matched the v0.4.3 ZIP. Sources include [item definitions and restock](../content/items.script), [feeding behavior](interactions.md), the local game files `ZS_vanilla/gamedata/{consumable,grenade,barter}.json`, `DLC/Underdogs/dlc.json`, and the bundled Mod API pages for item values, consumables and copying. The current game routines checked include `pet_keeper_trader_register`, `pet_food_info`, `pet_food_effects`, `pet_treat_eat` and `__mods_item_data_copy`. Values and estimates have not been measured in a live feeding trial.
