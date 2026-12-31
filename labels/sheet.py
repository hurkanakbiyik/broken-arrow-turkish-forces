"""sheet.py <project> <out.png>: every unit with its label and name, laid out like the game's deck screen"""
import sys, json, collections
from PIL import Image, ImageDraw, ImageFont
P, out = sys.argv[1:]; L = lambda t: json.load(open(f"{P}/data/pack_fa/{t}.json", encoding="utf-8")); C = f"{P}/dist/FreedomArrow/UserData/TurkishForces/cards/"
G = collections.defaultdict(list); names = ["Recon", "Infantry", "Combat vehicles", "Support", "Logistics", "Helicopters", "Aircraft"]
for u in L("Units"):
    if not u["IsUnitModification"]: G[u["CategoryType"]].append(u)
N, w, h = 9, 206, 142; f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", 17); f2 = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", 26); H = sum(56 + -(-len(v) // N) * h for v in G.values()); s = Image.new("RGB", (N * w + 40, H + 20), (31, 30, 32)); d = ImageDraw.Draw(s); y = 10; ink = (226, 245, 226)
for g in sorted(G):
    d.text((24, y + 14), f"{names[g]}  {len(G[g])}", font=f2, fill=(255, 208, 40)); y += 56
    for i, u in enumerate(sorted(G[g], key=lambda u: u["HUDName"])):
        X, Y = 20 + i % N * w, y + i // N * h; a = Image.open(C + u["ThumbnailFileName"] + ".png").convert("RGBA").resize((185, 96), Image.LANCZOS); s.paste(Image.new("RGB", a.size, ink), (X + 10, Y), a.getchannel("A").point(lambda v: v) if 0 else a.getchannel("A")); d.text((X + 103, Y + 114), u["HUDName"], font=f, fill=ink, anchor="mm")
    y += -(-len(G[g]) // N) * h
s.save(out); print(s.size)
