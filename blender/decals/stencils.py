"""stencils.py: painted markings. White on black = where the ink goes; the paint below shows through (shade.py)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
os.chdir(os.path.dirname(os.path.abspath(__file__))); F = lambda s: ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", s)
def text(name, lines, w=512, h=128, size=90, box=False):
    k = Image.new("L", (w * 2, h * 2)); d = ImageDraw.Draw(k)
    for i, t in enumerate(lines): d.text((w, h * 2 * (i + .5) / len(lines)), t, font=F(size * 2), fill=255, anchor="mm")
    if box: d.rectangle((8, 8, w * 2 - 9, h * 2 - 9), outline=255, width=10)
    k.filter(ImageFilter.GaussianBlur(1.2)).resize((w, h), Image.LANCZOS).convert("RGB").save(f"st_{name}.png")
text("nostep", ["NO STEP"], 384, 96, 70); text("noise", ["BASMA"], 384, 96, 78); text("danger", ["DİKKAT", "PERVANE"], 384, 192, 78, True); text("jet", ["DİKKAT", "HAVA ALIĞI"], 512, 192, 74, True); text("rescue", ["KURTARMA"], 512, 96, 70)
for n, t in dict(tb2="S-021", akinci="S-35", aksungur="21-004", anka="16-010", anka3="ANKA-3", kaan="0001", hurjet="22-0002", atak="17-1054").items(): text("no_" + n, [t], 512, 128, 104)
text("nitro", ["NİTROJEN 28 BAR", "YALNIZ YETKİLİ"], 512, 128, 50); text("tp", ["TB 5.5 BAR"], 512, 96, 72); text("lift", ["▲ KALDIRMA"], 512, 96, 72); text("maker_tusas", ["TUSAŞ"], 512, 128, 110); text("maker_baykar", ["BAYRAKTAR"], 768, 128, 112); text("fuel", ["YAKIT  F-54"], 512, 96, 72); text("jandarma", ["JANDARMA"], 768, 128, 118)
