#!/usr/bin/env python3
"""Onluk mockup ureticisi (AmberNookGifts).
Sahneler: Canva'dan saydam disa aktarilan katmanlar (onluk govdesi yari saydam golge).
Arkaya INKTEO rengi + tasarim konur, ustune katman biner. Bos katmanlar lisans geregi
repoda DEGIL: /mnt/project-files/etsy/hesap1/mockup/onluk/kutuphane/NN.png

  python3 onluk.py alan                      -> baski alanlarini olc, onluk.json yaz
  python3 onluk.py ilan SKU koyu.png acik.png --kisi kadin|erkek|hepsi [--ortam izgara]
"""
import sys, os, json, argparse, csv
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

KOK = os.path.dirname(os.path.abspath(__file__))
KUT = os.environ.get("ONLUK_KUT", "/mnt/project-files/etsy/hesap1/mockup/onluk/kutuphane/")
JS = os.path.join(KOK, "onluk.json")
RENK = {r["renk"]: r["hex"] for r in csv.DictReader(open(os.path.join(KOK, "..", "tisort", "tablolar", "inkteo-renkler.csv")))}
ONLUK_RENK = ["White", "Black", "Navy", "Forest Green", "Red", "Natural Sand", "Royal Blue", "Pink"]
ACIK_KUMAS = {"White", "Natural Sand", "Pink"}   # koyu murekkepli tasarim

# sahne bilgisi: kisi, ortam, aski
SAHNE = {
 "01":("erkek","izgara","beyaz"),"02":("erkek","izgara","siyah"),"03":("kadin","mutfak","beyaz"),
 "04":("kadin","mutfak","gri"),"05":("kadin","mutfak","siyah"),"06":("kadin","mutfak","siyah"),
 "07":("kadin","mutfak","beyaz"),"08":("kadin","mutfak","siyah"),"09":("erkek","izgara","beyaz"),
 "10":("erkek","izgara","gri"),"11":("erkek","mutfak","siyah"),"12":("erkek","mutfak","beyaz"),
 "13":("kadin","mutfak","beyaz"),"14":("kadin","mutfak","siyah"),"15":("kadin","mutfak","beyaz"),
 "16":("kadin","mutfak","siyah"),"17":("kadin","mutfak","beyaz"),"18":("kadin","mutfak","siyah"),
 "19":("kadin","mutfak","beyaz"),"20":("kadin","mutfak","siyah"),"21":("cift","mutfak","siyah"),
 "22":("cift","mutfak","siyah"),"23":("erkek","bar","siyah"),"24":("erkek","bar","siyah"),
 "25":("erkek","bar","siyah"),"26":("erkek","mutfak","siyah"),"27":("erkek","mutfak","siyah"),
 "28":("erkek","mutfak","siyah"),"29":("erkek","mutfak","siyah"),"30":("erkek","mutfak","siyah"),
 "31":("erkek","mutfak","siyah"),"32":("erkek","mutfak","siyah"),"33":("erkek","mutfak","siyah"),
 "34":("kadin","mutfak","siyah"),"35":("kadin","mutfak","siyah"),"36":("erkek","mutfak","siyah"),
 "37":("kadin","mutfak","siyah"),
}

def olc(yol):
    al = np.array(Image.open(yol).convert("RGBA"))[:, :, 3]
    m = ndimage.binary_opening(al < 250, iterations=3)
    lab, n = ndimage.label(m)
    alanlar = []
    for i in range(1, n + 1):
        b = lab == i
        if b.sum() < 0.03 * b.size: continue
        ys = np.where(b.any(1))[0]; y0, y1 = ys[0], ys[-1]
        sat = []
        for y in range(y0, y1 + 1):
            xs = np.where(b[y])[0]
            sat.append((y, xs[0], xs[-1]))
        sat = np.array(sat); H = y1 - y0
        ust = sat[(sat[:, 0] > y0 + 0.04 * H) & (sat[:, 0] < y0 + 0.30 * H)]
        W = float(np.median(ust[:, 2] - ust[:, 1]))
        govde = sat[(sat[:, 0] > y0 + 0.05 * H) & (sat[:, 0] < y0 + 0.55 * H)]
        cx = (govde[:, 1] + govde[:, 2]) / 2
        k, b0 = np.polyfit(govde[:, 0], cx, 1)
        aci = float(np.degrees(np.arctan(k)))
        aci = 0.0  # kullanici: yazi hep duz dursun, dondurme yok
        ust_y = y0 + 0.13 * W
        alanlar.append(dict(cx=round(float(k * (ust_y + 0.33 * W) + b0)), ust=round(float(ust_y)), gen=round(0.66 * W), aci=round(aci, 1)))
    alanlar.sort(key=lambda a: a["cx"])
    return alanlar

def bas(sahne, renk, tas_koyu, tas_acik, alanlar, boyut=2000):
    ov = Image.open(os.path.join(KUT, sahne + ".png")).convert("RGBA")
    zemin = Image.new("RGBA", ov.size, RENK[renk])
    tas = Image.open(tas_koyu if renk in ACIK_KUMAS else tas_acik).convert("RGBA")
    tas = tas.crop(tas.getbbox())
    for a in alanlar:
        g = a["gen"]; h = round(tas.height * g / tas.width)
        t = tas.resize((g, h), Image.LANCZOS)
        r, gg, b, al = t.split(); t.putalpha(al.point(lambda v: int(v * 0.94)))
        if abs(a["aci"]) > 0.4: t = t.rotate(a["aci"], expand=True, resample=Image.BICUBIC)
        zemin.alpha_composite(t, (a["cx"] - t.width // 2, a["ust"] - (t.height - h) // 2))
    zemin.alpha_composite(ov)
    return zemin.convert("RGB").resize((boyut, boyut), Image.LANCZOS)

if __name__ == "__main__":
    if sys.argv[1] == "alan":
        eski = json.load(open(JS)) if os.path.exists(JS) else {}
        d = {}
        for s in sorted(SAHNE):
            d[s] = eski[s] if eski.get(s, [{}])[0].get("elle") else olc(os.path.join(KUT, s + ".png"))
            print(s, d[s])
        json.dump(d, open(JS, "w"), indent=0)
    elif sys.argv[1] == "ilan":
        # python3 onluk.py ilan SKU koyu.png acik.png 35:Navy 12:White ...
        sku, koyu, acik = sys.argv[2:5]
        d = json.load(open(JS)); cik = os.path.join(KOK, "cikti", sku); os.makedirs(cik, exist_ok=True)
        for i, es in enumerate(sys.argv[5:], 1):
            s, r = es.split(":")
            bas(s, r, koyu, acik, d[s]).save(os.path.join(cik, f"{i}.jpg"), quality=90)
            print(sku, i, s, r, SAHNE[s])
