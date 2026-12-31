from PIL import Image, ImageDraw, ImageFont
import math
def star(d, c, r, a0, col):
    d.polygon([(c[0] + (r if i % 2 == 0 else r * .382) * math.cos(a0 + i * math.pi / 5), c[1] + (r if i % 2 == 0 else r * .382) * math.sin(a0 + i * math.pi / 5)) for i in range(10)], fill=col)
def flag(w=768, bg="#e30a17"):      # official construction of the Turkish flag, height G
    G = w / 1.5; k = 4; im = Image.new("RGB", (int(w * k), int(G * k)), bg); d = ImageDraw.Draw(im); G *= k; c = lambda x, r, f: d.ellipse((x - r, G / 2 - r, x + r, G / 2 + r), fill=f); c(G * .5, G * .25, "white"); c(G * .5625, G * .2, bg); star(d, (G * (.5625 - .2 + 1 / 3 + .125), G / 2), G * .125, math.pi, "white"); return im.resize((w, int(w / 1.5)), Image.LANCZOS)
flag().save("flag.png")
im = Image.new("RGB", (1024, 1024)); d = ImageDraw.Draw(im)
for r, c in ((512, "#d9dcde"), (480, "#c8102e"), (330, "#f2f2f2"), (180, "#c8102e")): d.ellipse((512 - r, 512 - r, 512 + r, 512 + r), fill=c)
def rnd(bg):
    k = Image.new("RGB", (1024, 1024), bg); d = ImageDraw.Draw(k)
    for r, c in ((500, "#c8102e"), (335, "#f2f2f2"), (175, "#c8102e")): d.ellipse((512 - r, 512 - r, 512 + r, 512 + r), fill=c)
    return k.resize((256, 256), Image.LANCZOS)
for n, bg in (("grey", "#a9adb1"), ("dgrey", "#5d646c"), ("navy", "#2b3440"), ("green", "#4a5238"), ("kaan", "#777d84")): rnd(bg).save(f"round_{n}.png")
def text(t, name, bg, fg, w=512, h=128, size=96):
    k = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(k); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size); b = d.textbbox((0, 0), t, font=f); d.text(((w - b[2] - b[0]) / 2, (h - b[3] - b[1]) / 2), t, font=f, fill=fg); k.save(f"{name}.png")
text("146 208", "plate", "#101010", "#e8e8e8"); text("152 734", "plate2", "#101010", "#e8e8e8")
