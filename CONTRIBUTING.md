# Contributing

Pull requests are welcome. For a larger change, open an issue first so that nobody does the work twice.

## Where things are

| Folder | Content |
|---|---|
| `tools/roster.py` | every unit: base unit, name, price, loadouts, weapons. Start here for balance and new units |
| `tools/builder.py`, `builder_fa.py`, `build.py` | turn the roster into data tables and check them |
| `data/pack_fa`, `data/pack` | the finished tables (with and without Freedom Arrow) |
| `src/` | the mod itself (C#, MelonLoader) |
| `blender/` | the 3D models as Python scripts for Blender 5.3: `models.py` (the vehicles), `kit.py` (bolts, hatches, wheels, tracks, wings), `shade.py` (paint and wear), `run.py` (bakes and exports), `fat.py` (compresses the textures) |
| `labels/` | unit labels (`make.py`) and specialization badges (`specs.py`), drawn with Pillow |
| `tests/` | merge test |

## Without the game data

Labels, badges, texts and models can be changed with Python and Blender alone:

    python labels/specs.py <output folder> preview.png
    python labels/make.py <output folder> preview.png all
    cd blender
    blender -b --factory-startup -P run.py -- pars8 <output folder> look      # quick pictures in daylight, about 20 seconds
    pip install --target <packages> etcpak numpy scipy Pillow
    ./all.sh <work folder> <packages> pars8                                    # full quality; the game files end up in <work folder>/game

## With the game data

`build.py` and the merge test need the unit tables of the game (and of Freedom Arrow) as JSON. They are not in this repository because they do not belong to us.

    python tools/build.py <game tables> <out>/pack [<Freedom Arrow tables>]
    dotnet run --project tests/MergeTest.csproj -- <tables> data/pack_fa
    dotnet build src/TurkishForces.csproj -c Release -p:Edition=FreedomArrow -p:Melon=<MelonLoader/net6> -p:Interop=<MelonLoader/Il2CppAssemblies>
    python tools/make_bamod.py <TurkishForcesFA.dll> "data/icons/turkiye flag.png" <readme> <out.bamod> <UserData folder>

`build.py` has to end with `CHECKS: all passed`. If you cannot run it, say so in the pull request and someone else will.

## Rules

- Your contribution is published under the licences of this project: Apache 2.0 for code, CC BY 4.0 for models and images. See [NOTICE](NOTICE).
- No files from the game, from Freedom Arrow or from other mods. Own work or work with a licence that allows it.
- No online or rated use, and nothing that hides the mod from the game's checks.
- For models and labels, add a picture to the pull request.
- Turrets: a cupola must name the turret it stands on, and the turret list keeps the order of the base unit. The builder does both; `build.py` checks it. If this is wrong, guns are invisible and do not fire.
- Say what you tested in the game and what you did not.
