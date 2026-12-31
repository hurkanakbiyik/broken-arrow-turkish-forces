"""usage: python make_bamod.py <TurkishForcesFA.dll> <preview.png> <readme> <out.bamod> [<folder UserData>]   (package format of Broken Arrow Mod Manager)"""
import sys, os, json, zipfile
dll, png, readme, out = sys.argv[1:5]; data = sys.argv[5] if len(sys.argv) > 5 else None
info = dict(id="turkishforces.freedomarrow", name="Turkish Forces for Freedom Arrow", version="0.6.0",
            description="Adds Türkiye as another nation to Freedom Arrow: 5 specializations, 166 units, 25 own 3D models. Offline skirmish and editor only. Contains no Freedom Arrow files.",
            requires={"freedomarrow.gameplay": ">=1.0.0", "freedomarrow.assets.live": ">=0.2.199"})
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("mod.json", json.dumps(info, ensure_ascii=False, indent=2)); z.write(dll, "Mods/TurkishForcesFA.dll"); z.write(png, "preview.png"); z.write(readme, "README.md")
    if data:
        for d, _, fs in os.walk(data):
            for f in sorted(fs): p = os.path.join(d, f); z.write(p, "UserData/" + os.path.relpath(p, data).replace("\\", "/"), zipfile.ZIP_STORED if f.endswith((".png", ".jpg")) else zipfile.ZIP_DEFLATED)
L = zipfile.ZipFile(out).infolist(); print("written", out, len(L), "files", round(os.path.getsize(out) / 2**20), "MB")
