# Turkish Forces for Broken Arrow

Adds Türkiye to [Broken Arrow](https://store.steampowered.com/app/1604270/Broken_Arrow/) as its own nation, on top of the
[Freedom Arrow](https://freedomarrow.app/) mod: 5 specializations, 166 units and 25 own 3D models.

![The 25 own models](docs/img/all_cards.jpg)

**[Download the latest version](https://github.com/hurkanakbiyik/broken-arrow-turkish-forces/releases/latest)** ·
**[Page with pictures of the units](https://hurkanakbiyik.github.io/broken-arrow-turkish-forces/)** ·
**[Report a problem](https://github.com/hurkanakbiyik/broken-arrow-turkish-forces/issues)**

This is a fan project. It has no connection to Steel Balalaika Studio, Slitherine, the Freedom Arrow team or any armed forces.

## Read this before you install

- **Offline only.** Use it in offline skirmish and in the mission editor. Do not take it into online lobbies: other players do not have these units.
- **The game's licence agreement.** Clause 3.4 forbids reverse engineering and derivative works without written permission. This mod, like other mods of this kind, does not have that permission. You use it at your own risk.
- **Reports.** The game checks for loaded mod loaders such as MelonLoader and reports them with your account. This mod does not hide from that check. It applies to Freedom Arrow with or without this add-on.
- Freedom Arrow sends the game log, Steam name and a list of mod files to its developers. That will include this add-on.

## What you get

| Badge | Specialization | Character |
|---|---|---|
| <img src="docs/img/SPEC_TR_CMD.png" width="56"> | Commando Brigades | Airborne shock infantry, a large F-16 fleet, light armour, solid artillery |
| <img src="docs/img/SPEC_TR_ARM.png" width="56"> | Armoured Corps | M60 and Leopard tanks, infantry fighting vehicles, strong artillery, no aircraft |
| <img src="docs/img/SPEC_TR_SOF.png" width="56"> | Special Forces Command | Maroon Berets with drones, attack helicopters and aircraft, no tanks |
| <img src="docs/img/SPEC_TR_MAR.png" width="56"> | Amphibious Marine Brigade | Heavy infantry in ZAHA vehicles, Altay tanks, wheeled PARS vehicles, no aircraft |
| <img src="docs/img/SPEC_TR_THU.png" width="56"> | Thunder Corps | Mine-resistant vehicles, police special operations, drones, airlift, F-16s |

- Own models for Bayraktar TB2 and AKINCI, AKSUNGUR, ANKA, ANKA-3, KAAN, Hürjet, T129 ATAK, PARS 6x6 and 8x8, Kirpi, Vuran, Cobra II, Ejder Yalçın, KAPLAN STA, ZAHA, KORKUT, HİSAR-A, HİSAR-O, SİPER, BORA, TRG-300 Kasırga and Roketsan Pusu. Bolts, hinges, weld seams, running gear, panel lines and wear are modelled, with 4096 textures and four detail levels each.

![Close-ups of the game models](docs/img/close_ups.jpg)

- The other units borrow a similar model from the game or from Freedom Arrow. The full list is in [data/unit_list_freedom_arrow.csv](data/unit_list_freedom_arrow.csv).
- A label in decks and lists for every unit, a card picture and an emblem for every own model.
- Three computer opponents that play Turkish decks: Demir (armour), Yıldırım (motorized) and Anadolu (marines).

## Install

You need Broken Arrow on Steam and Freedom Arrow 1.0.0c or newer (about 21 GB).

1. Install Freedom Arrow with its launcher and start it once with **PLAY** to see that it works. Close the game.
2. Download `TurkishForces-FreedomArrow-0.6.0.bamod` from [Releases](https://github.com/hurkanakbiyik/broken-arrow-turkish-forces/releases/latest) (about 480 MB, because of the detailed models).
3. Open Broken Arrow Mod Manager (from freedomarrow.app, "Manual install"), choose the game folder and add the file.
4. Start the game from **Steam** with **Play Anti-Cheat Disabled**. Do not use PLAY in the Freedom Arrow launcher for this: it moves every mod that is not its own to the `FA-parked-mods` folder, to keep online matches fair.
5. Check: `MelonLoader/Latest.log` in the game folder contains `Turkey added to database`.

**Update:** add the new `.bamod` in the Mod Manager. **Remove:** remove it there. Decks with Turkish units then stop working.
**Play online:** press PLAY in the Freedom Arrow launcher. It sets this add-on aside by itself.

## Use

1. Open the arsenal or the deck screen and choose the Turkish flag to see only Turkish units.
2. Create a new battlegroup, choose Türkiye and pick two of the five specializations.
3. Start an offline skirmish with that deck. The three Turkish opponents are in the list of computer players.

## If something is wrong

The log is `MelonLoader/Latest.log` in the game folder. Look for lines of "Turkish Forces for Freedom Arrow".

- `Guns of <unit>: all in place` means the unit has all its turrets and guns. A warning that starts with `Guns of` names the turret that is missing. Please open an issue with that line.
- After an update of the game or of Freedom Arrow the add-on may refuse to load. It then changes nothing and writes the reason to the log.
- A log can contain your player name. Read it before you post it.

**State of 0.6.0:** the offline checks pass. Version 0.4.0 has been played. The gun fix and badges from 0.5.0 and the rebuilt models of 0.6.0 still need a test in the game, so reports are welcome.

There is also an [edition without Freedom Arrow](docs/vanilla-edition.md), with borrowed models only. It is older and less tested.

## Contribute

Pull requests are welcome: balance, missing units, better models, translations, fixes. See [CONTRIBUTING.md](CONTRIBUTING.md) for the layout and the checks.

## Licence and credit

You may use, change and share this work, also in other mods, if you give credit where users can see it:

> Based on "Turkish Forces for Broken Arrow" by [hurkanakbiyik](https://github.com/hurkanakbiyik/broken-arrow-turkish-forces) and the Broken Arrow Türkiye community

- Code: [Apache License 2.0](LICENSE). Keep the [NOTICE](NOTICE) file with it.
- 3D models, card pictures, emblems, labels and badges: [CC BY 4.0](LICENSE-ART.txt).
- Data that comes from Broken Arrow or Freedom Arrow is not covered. It belongs to its owners.

## Sources

The unit list follows the concept document "BrokenArrow_TurkishArmedForces_Concept_r2_072025". Values it does not give are estimates.
The rows in `data/pack` and `data/pack_fa` start from the unit data of the game and of Freedom Arrow. Those belong to their owners. The models, card pictures, labels, badges and code were made for this mod.
