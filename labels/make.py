"""make.py <out dir> <preview png> inf|veh|all [key...]"""
import sys, os, json
from draw import *
O, prev, kind, *only = sys.argv[1:]; os.makedirs(O, exist_ok=True); J = {}
if kind in ("inf", "all"):
    from infantry import INF
    for k, f in INF.items(): J[k] = (lambda f=f: (lambda cv: (f(cv), cv)[1])(blank()))
if kind in ("veh", "air", "all"):
    from vehicles import VEH; from aircraft import AIR
    for k, f in ({**(VEH if kind != "air" else {}), **(AIR if kind != "veh" else {})}).items(): J[k] = (lambda f=f: vehicle(f().crop()))
if kind in ("own", "all"):
    from own import OWN
    for k, f in OWN.items(): J[k] = (lambda f=f: vehicle(f().crop()))
J = {k: v for k, v in J.items() if not only or k in only}; cols = 7; sheet = Image.new("RGB", (cols * 236, (len(J) + cols - 1) // cols * 150), (30, 30, 34)); d = ImageDraw.Draw(sheet); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 13)
for i, (k, v) in enumerate(J.items()):
    m = v(); a = finish(m); a.save(f"{O}/TR_{k}-Label.png", optimize=True); finish(m, True).save(f"{O}/TR_{k}-Label_OUTLINE.png", optimize=True); a = a.resize((231, 120), Image.LANCZOS); x, y = i % cols * 236, i // cols * 150; sheet.paste(a, (x, y), a); d.text((x + 116, y + 134), k, font=f, fill=(210, 215, 205), anchor="mm")
sheet.save(prev); print(len(J), "labels")
