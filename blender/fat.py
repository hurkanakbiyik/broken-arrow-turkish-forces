"""python fat.py <baked dir> <out dir> [models...]: PNG -> .fat, the compressed texture file the model loader reads first.
colour DXT1 (BC7 on aircraft, whose plain greys would show bands), normals BC5 at half size (baked in full size first), mask DXT5 (metal, occlusion, 0, smoothness). needs etcpak, numpy, scipy, Pillow"""
import sys, os, struct, time
import numpy as np, etcpak
from PIL import Image
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None
AIR = ("tb2", "akinci", "aksungur", "anka", "anka3", "kaan", "hurjet"); FMT = dict(bc1=10, bc3=12, bc7=25, bc5=27)
def load(p):
    """RGBA rows from the bottom up; empty space takes the colour of the nearest chart, so small mip levels show no dark seams"""
    a = np.array(Image.open(p).convert("RGBA"))[::-1]; no = a[..., 3] < 8
    if no.any() and not no.all():
        q = no[::2, ::2]; i = ndimage.distance_transform_edt(q, return_distances=False, return_indices=True); s = a[::2, ::2][i[0], i[1]]; f = s.repeat(2, 0).repeat(2, 1); a = np.where(no[..., None], f, a)
    return a
def half(a): return a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 4).astype(np.float32).mean((1, 3))
def write(a, kind, out, size=None):
    a = a.astype(np.float32)
    while size and a.shape[0] > size: a = half(a)
    w = a.shape[0]; body = b""; n = 0; f = dict(bc1=etcpak.compress_bc1, bc3=etcpak.compress_bc3, bc5=etcpak.compress_bc5)
    while True:
        b = a
        if kind == "bc5": v = a[..., :3] / 127.5 - 1; v /= np.maximum(1e-4, np.linalg.norm(v, axis=2, keepdims=True)); b = np.dstack([(v + 1) * 127.5, a[..., 3:]])
        d = np.ascontiguousarray(np.clip(b + .5, 0, 255).astype(np.uint8)).tobytes(); s = a.shape[0]
        body += etcpak.compress_bc7(d, s, s, None) if kind == "bc7" else f[kind](d, s, s); n += 1
        if s <= 4: break
        a = half(a)
    with open(out, "wb") as h: h.write(b"FAT1" + struct.pack("<6i", w, w, FMT[kind], n, 0 if kind in ("bc1", "bc7") else 1, len(body)) + body)
    return len(body)
def read(p):
    """first level of a .fat back to RGBA, for checking"""
    d = open(p, "rb").read(); w, h, f, n, l, c = struct.unpack_from("<6i", d, 4); q = d[28:28 + (w * h // 2 if f == 10 else w * h)]; assert len(d) == 28 + c and d[:4] == b"FAT1"
    md, k, t = {10: ("RGBA", 1, "DXT1"), 12: ("RGBA", 3, "DXT5"), 25: ("RGBA", 7, "BC7"), 27: ("RGB", 5, "BC5")}[f]; return np.array(Image.frombytes(md, (w, h), q, "bcn", k, t).convert("RGBA")), n
if __name__ == "__main__":
    R, O, *M = sys.argv[1:]; os.makedirs(O, exist_ok=True)
    for m in M:
        t = time.time(); p = f"{R}/{m}/tr_{m}"; o = f"{O}/tr_{m}"; c = load(p + ".png"); c[..., 3] = 255; s = write(c, "bc7" if m in AIR else "bc1", o + ".fat")
        k = load(p + "_mask.png"); s += write(np.dstack([k[..., 0], k[..., 1], k[..., 0] * 0, k[..., 2]]), "bc3", o + "_mask.fat"); s += write(load(p + "_n.png"), "bc5", o + "_n.fat", 2048); print(m, round(s / 2**20, 1), "MB", round(time.time() - t, 1), "s")
