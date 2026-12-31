"""finish.py <render dir> <out dir> [model...]: card picture, cut-out, hover picture, labels and an emblem for each model.
Sizes and look follow the game: portraits 816x550, labels 416x216."""
import sys, os, math, re
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "decals"))
R, O, *M = sys.argv[1:]; os.makedirs(O, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__))
AIR, LAND, AD, ART, SEA = ("#16324f", "#7fb2dd"), ("#2f3a22", "#a9b77a"), ("#3b2a16", "#e0a13c"), ("#3a1c1c", "#d9694c"), ("#123c44", "#63b7bd")
E = dict(tb2=("BAYRAKTAR TB2", "SİHA", AIR), akinci=("AKINCI", "BAYRAKTAR TİHA", AIR), aksungur=("AKSUNGUR", "TUSAŞ SİHA", AIR), anka=("ANKA", "TUSAŞ SİHA", AIR), anka3=("ANKA-3", "TUSAŞ", AIR), kaan=("KAAN", "MİLLÎ MUHARİP UÇAK", AIR), hurjet=("HÜRJET", "TUSAŞ", AIR), atak=("T129 ATAK", "TUSAŞ", AIR),
         pars8=("PARS 8x8", "FNSS", LAND), pars6=("PARS 6x6", "FNSS", LAND), kirpi4=("KİRPİ", "BMC 4x4", LAND), kirpi6=("KİRPİ 6x6", "BMC", LAND), kirpi2=("KİRPİ II", "BMC", LAND), vuran=("VURAN", "BMC", LAND), cobra2=("COBRA II", "OTOKAR", LAND), ejder=("EJDER", "NUROL MAKİNA", LAND), kaplan_sta=("KAPLAN STA", "FNSS", LAND), zaha=("ZAHA", "FNSS", SEA), pusu=("PUSU", "ROKETSAN", LAND),
         korkut=("KORKUT", "ASELSAN", AD), hisar_a=("HİSAR-A", "ASELSAN · ROKETSAN", AD), hisar_o=("HİSAR-O", "ASELSAN · ROKETSAN", AD), siper=("SİPER", "HAVA SAVUNMA", AD), bora=("BORA", "ROKETSAN", ART), kasirga=("KASIRGA", "ROKETSAN TRG-300", ART))
F = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/" + ("bahnschrift.ttf" if b else "arialbd.ttf"), s)
def silhouette(m):
    a = Image.open(f"{R}/{m}/{m}_side.png").convert("RGBA").getchannel("A").point(lambda v: 255 if v > 110 else 0); a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    n, k = ndimage.label(np.array(a) > 0, structure=np.ones((3, 3))); big = np.bincount(n.ravel()); big[0] = 0      # crumbs of thin aerials
    a = Image.fromarray(((big > big.max() * .02)[n] * 255).astype("uint8")); return a.crop(a.getbbox())
def fit(a, w, h): k = min(w / a.width, h / a.height); return a.resize((max(1, round(a.width * k)), max(1, round(a.height * k))), Image.LANCZOS)
def label(a, outline):
    W, H, K = 416, 216, 3; m = Image.new("L", (W * K, H * K)); s = fit(a, W * .83 * K, H * .56 * K).point(lambda v: 255 if v > 127 else 0); m.paste(s, ((W * K - s.width) // 2, int(H * .9 * K) - s.height)); m = m.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 127 else 0)
    if outline: m = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(13)))
    m = m.resize((W, H), Image.LANCZOS); sh = ImageChops.offset(m, 2, 3).filter(ImageFilter.GaussianBlur(2.5)).point(lambda v: int(v * .6)); out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.putalpha(sh); t = Image.new("RGBA", (W, H), (255, 255, 255, 0)); t.putalpha(m); out.alpha_composite(t); return out
def arc_text(im, text, r, size, fill, bottom=False, gap=1.0):
    """text along a circle around the middle"""
    f = F(size); w = [f.getlength(c) * gap + size * .06 for c in text]; tot = sum(w) / r; a = -tot / 2; c = im.width / 2
    for ch, x in zip(text, w):
        t = a + x / r / 2; g = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0)); ImageDraw.Draw(g).text((size, size), ch, font=f, fill=fill, anchor="mm")
        if bottom: g = g.rotate(math.degrees(t), resample=Image.BICUBIC); p = (c + r * math.sin(t), c + r * math.cos(t))
        else: g = g.rotate(-math.degrees(t), resample=Image.BICUBIC); p = (c + r * math.sin(t), c - r * math.cos(t))
        im.alpha_composite(g, (int(p[0] - size), int(p[1] - size))); a += x / r
def emblem(m, a):
    name, sub, (dark, tone) = E[m]; Z = 1536; c = Z / 2; im = Image.new("RGBA", (Z, Z), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ring = lambda r, col: d.ellipse((c - r, c - r, c + r, c + r), fill=col)
    ring(760, "#101418"); ring(742, "#d8dadb"); ring(722, "#b3101c"); ring(520, "#d8dadb"); ring(504, dark)
    q = Image.new("RGBA", (Z, Z), (0, 0, 0, 0)); e = ImageDraw.Draw(q)                       # faint contour lines behind the vehicle
    for i in range(-6, 7): e.line([(c - 520, c + i * 78 + 60), (c + 520, c + i * 78 - 60)], fill=tuple(int(tone[j:j + 2], 16) for j in (1, 3, 5)) + (46,), width=20)
    k = Image.new("L", (Z, Z)); ImageDraw.Draw(k).ellipse((c - 504, c - 504, c + 504, c + 504), fill=255); im.paste(Image.alpha_composite(im, q), (0, 0), k); d = ImageDraw.Draw(im)
    x, y, r = c - 40, c - 285, 118; d.ellipse((x - r, y - r, x + r, y + r), fill="#f4f4f4"); g = Image.new("L", (Z, Z)); ImageDraw.Draw(g).ellipse((x + 30 - r * .8, y - r * .8, x + 30 + r * .8, y + r * .8), fill=255); im.paste(dark, (0, 0), g); d = ImageDraw.Draw(im)
    sx, sr = x + 122, 60; d.polygon([(sx + (sr if i % 2 == 0 else sr * .382) * math.cos(math.pi + i * math.pi / 5), y + (sr if i % 2 == 0 else sr * .382) * math.sin(math.pi + i * math.pi / 5)) for i in range(10)], fill="#f4f4f4")
    s = fit(a, 860, 460); X, Y = int(c - s.width / 2), int(c + 95 - s.height / 2); im.paste("#080a0c", (X + 10, Y + 14), s); im.paste("#f4f4f4", (X, Y), s)
    n = 178
    while F(n).getlength(name) * 1.08 > 1480: n -= 6
    arc_text(im, name, 622, n, "#ffffff"); n = 104
    while F(n).getlength(sub) * 1.06 > 1050: n -= 4
    arc_text(im, sub, 622, n, "#ffffff", True); d = ImageDraw.Draw(im); [d.ellipse((c + t * 622 - 20, c - 20 + 60, c + t * 622 + 20, c + 20 + 60), fill="#ffffff") for t in (-1, 1)] if len(name) < 11 else None
    return im.resize((512, 512), Image.LANCZOS)
def cards(m, em):
    full = Image.open(f"{R}/{m}/{m}_full.png").convert("RGB").resize((816, 550)); full = ImageEnhance.Contrast(full).enhance(1.06); W, H = full.size
    v = Image.new("L", (W, H)); ImageDraw.Draw(v).ellipse((-W * .12, -H * .1, W * 1.12, H * 1.15), fill=255); v = v.filter(ImageFilter.GaussianBlur(90)); full = Image.composite(full, ImageEnhance.Brightness(full).enhance(.45), v)
    e = em.resize((124, 124), Image.LANCZOS); full.paste(e.convert("RGB"), (590, 74), e); full.save(f"{O}/TR_{m}.jpg", quality=93)
    c = Image.open(f"{R}/{m}/{m}_cut.png").convert("RGBA").resize((816, 550)); al = c.getchannel("A"); g = ImageEnhance.Color(c.convert("RGB")).enhance(.35); g = ImageEnhance.Brightness(g).enhance(1.25); r_, g_, b_ = g.split(); c = Image.merge("RGBA", (r_.point(lambda v: int(v * .93)), g_, b_.point(lambda v: int(v * .93)), al)); c.save(f"{O}/TR_{m}_BASIC.png", optimize=True)
    k = Image.new("L", (W, H)); ImageDraw.Draw(k).ellipse((W * .07, H * .1, W * .93, H * .9), fill=255); h = full.convert("RGBA"); h.putalpha(k.filter(ImageFilter.GaussianBlur(22))); h.save(f"{O}/TR_{m}_HOVER.png", optimize=True)
for m in (M or E):
    if not os.path.exists(f"{R}/{m}/{m}_side.png"): print("missing", m); continue
    a = silhouette(m); em = emblem(m, a); em.save(f"{O}/TR_{m}_EMBLEM.png", optimize=True); em.save(f"{R}/{m}/{m}_emblem.png"); cards(m, em)      # the labels come from labels/make.py
