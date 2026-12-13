#!/usr/bin/env python3
"""Two Color Totebag (INKTEO 0042) mockup ureticisi.
Sahneler Canva AI ile uretildi (bordo seritli bos canta): /mnt/project-files/etsy/hesap1/mockup/canta/kutuphane/N.png
Serit/sap rengi bordodan INKTEO renklerine cevrilir, tasarim 11x6 inc baski alanina basilir.
  python3 canta.py test tasarim.png cikti.jpg
"""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage
KUT = os.environ.get("CANTA_KUT", "/mnt/project-files/etsy/hesap1/mockup/canta/kutuphane/")
RENK = {"Black": (34, 31, 30), "Navy": (31, 42, 68), "Maroon": None, "Brown": (139, 78, 28)}

def analiz(im):
    a = np.asarray(im.convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r > g * 2.2) & (r > b * 1.5) & (r < 200) & (r > 40) & (g < 80)
    m = ndimage.binary_closing(m, iterations=2)
    lab, n = ndimage.label(m)
    buyuk = np.argmax(ndimage.sum(m, lab, range(1, n + 1))) + 1
    ys, xs = np.where(lab == buyuk)
    kutu = (xs.min(), ys.min(), xs.max(), ys.max())
    tut = np.zeros_like(m); pay = (kutu[2] - kutu[0]) * 0.03
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl[1].start >= kutu[0] - pay and sl[1].stop <= kutu[2] + pay and sl[0].stop <= kutu[3] + pay: tut |= lab == i
    # alt bant: maskenin genisligin %85'ini kapladigi satirlar
    W = kutu[2] - kutu[0]
    dolu = tut[:, kutu[0]:kutu[2]].sum(1) > 0.85 * W
    bant_ust = np.where(dolu)[0].min()
    # govde ustu: sol kenar seridinin basladigi satir
    kenar = tut[:, kutu[0]:kutu[0] + max(8, W // 40)].any(1)
    govde_ust = np.where(kenar)[0].min()
    return tut, dict(x0=int(kutu[0]), x1=int(kutu[2]), ust=int(govde_ust), bant=int(bant_ust))

def bas(sahne, renk, tasarim, boyut=2000):
    im = Image.open(os.path.join(KUT, f"{sahne}.png")).convert("RGB")
    tut, k = analiz(im)
    a = np.asarray(im).astype(float)
    # tasarim: INKTEO baski alani 11x6 inc, govde genisliginin ~%64'u, krem alanin %36-%89'u
    W = k["x1"] - k["x0"]; H = k["bant"] - k["ust"]
    pw = int(0.64 * W); ph = int(0.33 * H); cx = (k["x0"] + k["x1"]) // 2; py = int(k["ust"] + 0.57 * H)  # kurdelenin altinda kalan kisim (baski alani %36-%89)
    t = Image.open(tasarim).convert("RGBA"); t = t.crop(t.getbbox())
    o = min(pw / t.width, ph / t.height); t = t.resize((int(t.width * o), int(t.height * o)), Image.LANCZOS)
    kat = Image.new("RGBA", im.size, (255, 255, 255, 0))
    kat.paste(t, (cx - t.width // 2, py + (ph - t.height) // 2))
    ka = np.asarray(kat).astype(float); al = ka[..., 3:4] / 255 * 0.95
    al[tut] = 0                                    # kurdele/sap tasarimin ustunde kalir
    krem = a / np.clip(a.max(axis=(0, 1)) * 0 + 235, 1, 255)   # kumas dokusu icin carpma
    a = a * (1 - al) + (ka[..., :3] * np.clip(krem, 0, 1.05)) * al
    if RENK[renk]:
        lum = a.mean(-1); ref = np.median(lum[tut])
        yeni = np.clip(lum[..., None] / ref, 0.3, 2.2) * np.array(RENK[renk], float)
        yumu = ndimage.gaussian_filter(tut.astype(float), 1.2)[..., None]
        a = a * (1 - yumu) + np.clip(yeni, 0, 255) * yumu
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8")).resize((boyut, boyut), Image.LANCZOS), k

if __name__ == "__main__":
    # python3 canta.py ilan SKU tasarim.png  -> cikti/SKU/1..8.jpg (8 sahne, renkler donusumlu)
    # python3 canta.py test tasarim.png cikti.jpg
    R = ["Black", "Navy", "Maroon", "Brown"]
    if sys.argv[1] == "ilan":
        sku, tas = sys.argv[2:4]; kay = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        cik = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cikti", sku); os.makedirs(cik, exist_ok=True)
        sira = [(1 + (i + kay * 3) % 8) for i in range(8)]
        for i, s_ in enumerate(sira, 1):
            bas(s_, R[(i - 1 + kay) % 4], tas)[0].save(os.path.join(cik, f"{i}.jpg"), quality=90)
    else:
        tas, cik = sys.argv[2], sys.argv[3]
        sh = Image.new("RGB", (8 * 500, 500))
        for i in range(8):
            im, k = bas(i + 1, R[i % 4], tas, 500); print(i + 1, k); sh.paste(im, (i * 500, 0))
        sh.save(cik, quality=88)
