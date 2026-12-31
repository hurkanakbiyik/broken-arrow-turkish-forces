# The edition without Freedom Arrow (0.1.1)

Adds Türkiye as a third faction next to the USA and Russia: 5 specializations and 166 units,
based on "BrokenArrow_TurkishArmedForces_Concept_r2_072025.pdf".

**State:** the data and the merge code pass their offline tests and the DLL compiles against game version 1.5.0.2.
The scenario database loads in the mission editor and shows the Turkish units. The DLL has not been run yet.

## Read before installing
- **EULA:** clause 3.4 of the game's agreement forbids reverse engineering and derivative works without written permission.
  This mod needs both. Clauses 14 and 15 forbid cheating.
- **Reporting:** the game regularly checks the names of loaded DLLs and sends an automatic report, tied to your account,
  when one matches its list. MelonLoader is on that list by name, so expect a report. This mod does not hide from that check or change it.
- **Skirmish only.** Never use it in rated or custom lobbies. Do not install it in the normal, anti-cheat protected game folder.

## Two versions
| | Scenario database (recommended first) | DLL mod |
|---|---|---|
| File | `db.zip`: build it yourself (see Rebuild), it holds the full game data and is not published | `TurkishForces.dll` from Releases |
| Needs MelonLoader | No | Yes |
| Triggers the DLL report | Not expected, nothing is injected | Yes |
| Where Turkey appears | Only in the scenario that contains the file | Hangar, skirmish lobby, bots |
| Flag, emblems, Turkish text | No (borrowed emblems, no flag, English) | Yes |

### Using the scenario database
1. In the game's mission editor, create and save a new scenario. It gets its own folder under `Scenarios`.
2. Close the editor and copy `db.zip` into that folder, next to the `.bascr` file.
3. Open the scenario again. The Turkish units and specializations should be in the unit and deck lists.
The game accepts this file in Scenario and Skirmish lobbies and refuses it in Rating and Custom ones.
After a game update, rebuild the file, because it contains a full copy of the unit data. Do not publish it for the same reason.

### Filter and showcase
- The editor's unit list only has Russia and USA nation buttons. `db.zip` therefore adds an extra specialization, "Türkiye - all units",
  to the USA row. It uses the emblem of the Russian Mechanized Infantry.
- `tools/make_showcase.py` writes a scenario on Test_map with all 166 Turkish units in rows. Copy its folder to `Scenarios`.

## Install the DLL mod (separate copy of the game)
1. Make a second copy of the game folder. Leave the original unchanged.
2. Install the .NET 6 Desktop/Runtime x64 and MelonLoader 0.7.x (x64) in the copy.
3. Put `TurkishForces.dll` in the copy's `Mods` folder.
4. Start `BrokenArrow.exe` in the copy. The first start takes longer, because MelonLoader generates its files.
5. `MelonLoader/Latest.log` should say "Turkey added to database".

Uninstall: delete `TurkishForces.dll`. Decks with Turkish units will no longer load.

## Limits
- No new 3D models: every unit uses the model, picture and voice of a similar US or Russian unit. See `data/unit_list.csv`.
- Unit prices and statistics that the PDF does not give are my own estimates and are not balanced by play.
- Maps with their own unit database use the normal one instead. Change `KeepInScenarios` in `UserData/MelonPreferences.cfg`.
- A game update can break the mod. It then leaves the game's data unchanged and writes the reason to the log.

## Rebuild
    python tools/build.py <decrypted vanilla tables> data/pack
    python tools/make_dbzip.py <decrypted vanilla tables> data/pack data/text.json db.zip
    python tools/make_showcase.py <template .bascr> <template meta.json> db.zip <new folder>
    dotnet build src/TurkishForces.csproj -c Release -p:Melon=<MelonLoader/net6> -p:Interop=<MelonLoader/Il2CppAssemblies>
    dotnet run --project tests/MergeTest.csproj -- <decrypted vanilla tables> data/pack
