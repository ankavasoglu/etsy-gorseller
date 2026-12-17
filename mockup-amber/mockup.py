#!/usr/bin/env python3
"""AmberNookGifts mockup kutuphanesi: tasarimi satin alinan mockuplara basar ve
ilan basina kapak mockup + rengini dondurur.

Kullanim:
  python3 mockup-amber/mockup.py ilan SKU TASARIM.png [TASARIM2.png] [--urun tshirt] [--cikti KLASOR]
      -> KLASOR/SKU/1.jpg (kapak) + 2..5.jpg (ic fotolar). Atama atamalar.json'a yazilir,
         ayni SKU tekrar uretilirse ayni kapak cikar.
  python3 mockup-amber/mockup.py tek KOD RENK TASARIM.png CIKTI.jpg

Iki tasarim dosyasi verilirse (acik ve koyu yazili) tisort rengine gore kontrasti yuksek olan secilir.
Bos mockuplar: MOCKUP_KUTUPHANE (varsayilan /mnt/project-files/etsy/hesap1/mockup/kutuphane/).
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image, ImageFilter

BURASI = os.path.dirname(os.path.abspath(__file__))
KUT = os.environ.get("MOCKUP_KUTUPHANE", "/mnt/project-files/etsy/hesap1/mockup/kutuphane/")
CFG = json.load(open(os.path.join(BURASI, "kutuphane.json"), encoding="utf-8"))
MOCK = CFG["mockuplar"]
ATAMA = os.path.join(BURASI, "atamalar.json")
OUT = 2000
# Kapakta renk sirasi: vitrin yan yana ayni tonu gostermesin diye acik/koyu/renkli karisik.
RENK_SIRA = ["black", "white", "navy", "sand", "maroon", "sport-grey", "forest-green", "light-pink",
             "royal", "natural", "red", "charcoal", "light-blue", "military-green"]
MIN_KONTRAST = 0.60


def renkler(kod):
    m = MOCK[kod]
    d = os.path.join(KUT, kod)
    var = {os.path.splitext(f)[0] for f in os.listdir(d)} if os.path.isdir(d) else set()
    izin = set(m.get("renkler") or CFG["satilan_renkler"])
    return [r for r in RENK_SIRA if r in var and r in izin]


def poz(kod, renk):
    m = MOCK[kod]
    p = m["pozlar"][m["renk_poz"][renk]] if "pozlar" in m else m["poz"]
    # renk_ozel: kullanicinin tek tek duzelttirdigi kareler (yalniz o renk icin poz farki)
    return {**p, **m.get("renk_ozel", {}).get(renk, {})}


def kirp(path):
    d = Image.open(path).convert("RGBA")
    b = d.getchannel("A").getbbox()
    d = d.crop(b) if b else d
    # Fotografli tasarimlarda kontrast yalnizca yazi/sus katmanindan olculur (yan dosya *.olcum.png)
    o = os.path.splitext(path)[0] + ".olcum.png"
    if os.path.exists(o):
        d.info["olcum"] = Image.open(o).convert("RGBA")
    return d


def _coef(dst, src):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def kumas_rengi(mock, p):
    """Baski alaninin ortanca rengi (0-1)."""
    W = mock.width
    x0, x1 = int((p["cx"] - p["gen"] / 2) * W), int((p["cx"] + p["gen"] / 2) * W)
    y0, y1 = int(p["ust"] * W), int((p["ust"] + p["gen"]) * W)
    a = np.asarray(mock.crop((x0, y0, x1, y1)).resize((60, 60))).reshape(-1, 3) / 255.0
    return np.median(a, axis=0)


def kontrast(design, kumas):
    """Tasarimin opak piksellerinden kumastan belirgin ayrisanlarin orani."""
    t = design.info.get("olcum", design).copy()
    t.thumbnail((240, 240))
    a = np.asarray(t).astype(np.float32) / 255
    op = a[..., 3] > 0.5
    if not op.any():
        return 0.0
    w = np.array([0.299, 0.587, 0.114], np.float32)
    fark = np.abs(a[..., :3][op] @ w - float(np.asarray(kumas, np.float32) @ w))
    return float((fark > 0.24).mean())


def bas(mock, design, p, opak=0.96):
    """Tasarimi buyuk ve yakaya ortali basar; kumas golgesi ve kirisikligi korunur."""
    mock = mock.convert("RGB")
    W, H = mock.size
    gen = p["gen"] * W
    yuk_max = gen * 1.22
    s = min(gen / design.width, yuk_max / design.height)
    dw, dh = design.width * s, design.height * s
    cx, ust = p["cx"] * W, p["ust"] * H
    aci = np.deg2rad(p.get("aci", 0))
    kose = [(-dw / 2, 0), (dw / 2, 0), (dw / 2, dh), (-dw / 2, dh)]
    quad = [(cx + x * np.cos(aci) - y * np.sin(aci), ust + x * np.sin(aci) + y * np.cos(aci)) for x, y in kose]
    src = [(0, 0), (design.width, 0), (design.width, design.height), (0, design.height)]
    w = design.transform((W, H), Image.PERSPECTIVE, _coef(quad, src), Image.BICUBIC)
    m = np.asarray(mock).astype(np.float32) / 255
    lum = m @ np.array([0.299, 0.587, 0.114], np.float32)
    L = Image.fromarray((lum * 255).astype(np.uint8))
    big = np.asarray(L.filter(ImageFilter.GaussianBlur(W / 40))).astype(np.float32) / 255
    fine = np.asarray(L.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
    shade = np.clip(fine / np.maximum(big, 0.05), 0.6, 1.2)
    g = np.asarray(L.filter(ImageFilter.GaussianBlur(4))).astype(np.float32) / 255
    gy, gx = np.gradient(g)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx = np.clip(xx + gx * 200, 0, W - 1).astype(np.int32)
    sy = np.clip(yy + gy * 200, 0, H - 1).astype(np.int32)
    w = (np.asarray(w).astype(np.float32) / 255)[sy, sx]
    a = w[..., 3:4] * opak
    ink = w[..., :3] * shade[..., None]
    out = m * (1 - a) + ink * a
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def uret(kod, renk, tasarimlar, cikti=None):
    mock = Image.open(os.path.join(KUT, kod, renk + ".jpg")).convert("RGB")
    if mock.size != (OUT, OUT):
        mock = mock.resize((OUT, OUT), Image.LANCZOS)
    p = poz(kod, renk)
    k = kumas_rengi(mock, p)
    d = max(tasarimlar, key=lambda t: kontrast(t, k))
    img = bas(mock, d, p)
    if cikti:
        os.makedirs(os.path.dirname(cikti) or ".", exist_ok=True)
        img.save(cikti, quality=92)
    return img


_KUMAS = {}


def uygun(kod, renk, tasarimlar):
    if (kod, renk) not in _KUMAS:
        mock = Image.open(os.path.join(KUT, kod, renk + ".jpg")).convert("RGB")
        _KUMAS[(kod, renk)] = kumas_rengi(mock, poz(kod, renk))
    k = _KUMAS[(kod, renk)]
    return max(kontrast(t, k) for t in tasarimlar) >= MIN_KONTRAST


# ------------------------------------------------------------ dondurme kurali
def havuz(tur, urun):
    hedef = {"tshirt": ["tshirt"], "sweatshirt": ["sweatshirt"], "cocuk": ["cocuk"],
             "hepsi": ["tshirt", "sweatshirt"]}[urun]
    return [k for k, m in MOCK.items() if m["tur"] == tur and m["urun"] in hedef
            and m.get("sezon", "yil") == "yil" and renkler(k)]


def sahne(kod, renk):
    m = MOCK[kod]
    return kod + ":" + m["renk_poz"][renk] if "pozlar" in m else kod


def kapak_sec(sku, tasarimlar, urun="tshirt", kisi=None):
    """Kayitli atama varsa onu, yoksa en az kullanilan sahne + rengi secer.
    Son 2 ilanin sahnesi ve son 3 ilanin rengi tekrar edilmez."""
    at = json.load(open(ATAMA)) if os.path.exists(ATAMA) else {"sira": [], "ilan": {}}
    if sku in at["ilan"]:
        return at["ilan"][sku], at
    gecmis = [at["ilan"][s]["kapak"] for s in at["sira"]]
    son_sahne = [sahne(*g) for g in gecmis[-2:]]
    son_renk = [g[1] for g in gecmis[-3:]]
    son_kisi = MOCK[gecmis[-1][0]].get("kisi") if gecmis else None
    say_s, say_r = {}, {}
    for g in gecmis:
        say_s[sahne(*g)] = say_s.get(sahne(*g), 0) + 1
        say_r[g[1]] = say_r.get(g[1], 0) + 1
    aday = []
    for kod in havuz("kapak", urun):
        if kisi and MOCK[kod].get("kisi") != kisi:
            continue
        for r in renkler(kod):
            if MOCK[kod].get("renk_poz", {}).get(r) == "kahve":
                continue  # yandan durus, kapakta kullanilmaz
            if not uygun(kod, r, tasarimlar):
                continue
            ceza = 100 * (sahne(kod, r) in son_sahne) + 100 * (r in son_renk) + 10 * (MOCK[kod].get("kisi") == son_kisi)
            aday.append((ceza + 3 * say_s.get(sahne(kod, r), 0) + 2 * say_r.get(r, 0), RENK_SIRA.index(r), kod, r))
    if not aday:
        raise SystemExit("Bu tasarima uygun kapak bulunamadi")
    aday.sort()
    _, _, kod, r = aday[0]
    # ic fotolar: kapaktan farkli sahne ve renk, birbirinden de farkli
    ic, kul_s, kul_r = [], {sahne(kod, r)}, {r}
    sirali = havuz("ic", "tshirt") + havuz("kapak", "hepsi") + havuz("kapak", "cocuk")
    n = len(at["sira"])
    sirali = sirali[n % len(sirali):] + sirali[:n % len(sirali)]
    haric = set(filter(None, os.environ.get("MOCKUP_HARIC", "").split(",")))  # or. cocuk,baba (yetiskin mizahi)
    for k2 in sirali:
        if len(ic) == 6:
            break
        if k2 in haric:
            continue
        if kisi == "kadin" and MOCK[k2].get("kisi") in ("erkek", "aile", "cocuk"):
            continue  # kadin konseptli tasarim yalnizca kadin modelde gorunur
        if kisi == "erkek" and MOCK[k2].get("kisi") in ("kadin", "cocuk"):
            continue
        rl = renkler(k2)
        rl = rl[(n * 3) % len(rl):] + rl[:(n * 3) % len(rl)]
        for r2 in rl:
            if sahne(k2, r2) in kul_s or (r2 in kul_r and len(rl) > 1) or not uygun(k2, r2, tasarimlar):
                continue
            ic.append([k2, r2]); kul_s.add(sahne(k2, r2)); kul_r.add(r2)
            break
    kayit = {"kapak": [kod, r], "ic": ic}
    at["ilan"][sku] = kayit
    at["sira"].append(sku)
    return kayit, at


def ilan(sku, yollar, urun, cikti, kaydet=True, kisi=None):
    tas = [kirp(y) for y in yollar]
    kayit, at = kapak_sec(sku, tas, urun, kisi)
    for i, (kod, r) in enumerate([kayit["kapak"]] + kayit["ic"], 1):
        uret(kod, r, tas, os.path.join(cikti, sku, f"{i}.jpg"))
    if kaydet:
        json.dump(at, open(ATAMA, "w"), indent=1)
    return kayit


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="komut", required=True)
    a = sub.add_parser("ilan"); a.add_argument("sku"); a.add_argument("tasarim", nargs="+")
    a.add_argument("--urun", default="tshirt", choices=["tshirt", "sweatshirt", "cocuk", "hepsi"])
    a.add_argument("--cikti", default=os.path.join(BURASI, "cikti"))
    a.add_argument("--kisi", choices=["kadin", "erkek", "cocuk"], help="kapaktaki model (or. Grandma tasarimi icin kadin)")
    b = sub.add_parser("tek"); b.add_argument("kod"); b.add_argument("renk"); b.add_argument("tasarim"); b.add_argument("cikti")
    x = ap.parse_args()
    if x.komut == "ilan":
        print(sku := x.sku, json.dumps(ilan(sku, x.tasarim, x.urun, x.cikti, kisi=x.kisi)))
    else:
        uret(x.kod, x.renk, [kirp(x.tasarim)], x.cikti)
