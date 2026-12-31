"""gallery.py <scratch>: copies the newest renders to ..\\preview and rewrites the page (it reloads itself every 20 s)."""
import sys, os, re, time, html
from PIL import Image
S = sys.argv[1]; P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "preview"); os.makedirs(P, exist_ok=True)
NAMES = dict(tb2="Bayraktar TB2", akinci="Bayraktar AKINCI", aksungur="TAI AKSUNGUR", anka="TAI ANKA", anka3="TAI ANKA-3", kaan="TUSAS KAAN", hurjet="TUSAS Hürjet", atak="T129 ATAK", pars8="FNSS PARS 8x8", pars6="FNSS PARS 6x6", kirpi4="BMC Kirpi 4x4", kirpi6="BMC Kirpi 6x6", kirpi2="BMC Kirpi II", vuran="BMC Vuran", cobra2="Otokar Cobra II", ejder="Ejder Yalçın", korkut="KORKUT", kaplan_sta="KAPLAN STA", zaha="FNSS ZAHA", hisar_a="HİSAR-A", hisar_o="HİSAR-O", siper="SİPER", bora="BORA", kasirga="TRG-300 Kasırga", pusu="Roketsan Pusu")
order = re.findall(r'@model\("(\w+)"', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "models.py"), encoding="utf-8").read()); body = []; n = 0
for m in order:
    figs = []; stage = "waiting"
    for k in ("card", "emblem", "v0", "v1", "v2", "side"):
        src = f"{S}/m3d/{m}/{m}_{k}.png" if k != "card" else os.path.join(P, "..", "dist", "FreedomArrow", "UserData", "TurkishForces", "cards", f"TR_{m}.jpg")
        if not os.path.exists(src): continue
        t = int(os.path.getmtime(src)); dst = f"{P}/{m}_{k}.jpg"
        if not os.path.exists(dst) or os.path.getmtime(dst) < t:
            im = Image.open(src).convert("RGBA"); bg = Image.new("RGBA", im.size, (74, 80, 86, 255)); bg.alpha_composite(im); bg.convert("RGB").save(dst, quality=90)
        figs.append(f'<a href="{m}_{k}.jpg?{t}" target="_blank"><img src="{m}_{k}.jpg?{t}" alt="{m} {k}"></a>'); stage = time.strftime("%H:%M", time.localtime(t))
    n += bool(figs); body.append(f"<section><h2>{html.escape(NAMES.get(m, m))}<small>{stage}</small></h2><div>{''.join(figs) or '<p>Not rendered yet</p>'}</div></section>")
open(f"{P}/index.html", "w", encoding="utf-8").write(f"""<!doctype html><meta charset=utf-8><meta http-equiv=refresh content=20><title>Turkish Forces: model progress</title><style>body{{background:#16191d;color:#dfe3e6;font:15px/1.4 Segoe UI,sans-serif;margin:24px}}h1{{font-size:20px;font-weight:600}}h2{{font-size:16px;font-weight:600;margin:26px 0 8px}}small{{color:#8b949c;font-weight:400;margin-left:10px}}div{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:6px}}img{{width:100%;display:block}}p{{color:#8b949c}}</style><h1>Turkish Forces: {n} of {len(order)} models rendered</h1><p>Updated {time.strftime('%H:%M:%S')}. Click an image to enlarge it.</p>{''.join(body)}""")
print(n, "of", len(order), os.path.abspath(P))
