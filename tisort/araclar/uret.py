#!/usr/bin/env python3
"""HeppyBirthday tisort ilan gorselleri ureticisi.

tisort/urunler.json'daki her urun icin repo kokunde <SKU>/ klasorune
1.jpg, 2.jpg ... (2000x2000) ve video.mp4 uretir.

Girdiler:
  tisort/tasarimlar/<dosya>.png   seffaf baski dosyasi (yer tutuculu ve ornek dolu hali)
  tisort/mockuplar/<ad>.png|jpg   bos tisort fotografi (kare)
  tisort/mockuplar.json           her mockup icin baski alani koseleri
  tisort/tablolar/*.csv           renk ve beden tablolari

Kullanim:  python3 tisort/araclar/uret.py [SKU ...]   (bos = hepsi)
"""
import csv, json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(KOK, "tisort")
FONT = os.path.join(T, "fonts")
OUT = 2000
PRINT_AR = 4500 / 5400  # baski alani en/boy


def F(name, size):
    return ImageFont.truetype(os.path.join(FONT, name), int(size))


# ------------------------------------------------------------ yerlestirme
def normalize_design(path):
    """Tasarimi 4500x5400 baski alanina oturtur (ust-orta hizali)."""
    d = Image.open(path).convert("RGBA")
    bbox = d.getchannel("A").getbbox()
    if bbox:
        d = d.crop(bbox)
    W, H = 4500, 5400
    s = min(W * 0.92 / d.width, H * 0.90 / d.height)
    d = d.resize((max(1, int(d.width * s)), max(1, int(d.height * s))), Image.LANCZOS)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c.alpha_composite(d, ((W - d.width) // 2, int(H * 0.04)))
    return c


def persp_coeffs(dst, src):
    """PIL PERSPECTIVE katsayilari: cikti(dst) noktasindan girdi(src) noktasina."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def place(mock, design, quad, opacity=0.96, warp_px=6):
    """Tasarimi mockup'taki dortgene yerlestirir; kumas golgesi ve kirisiklik uygular."""
    mock = mock.convert("RGB")
    W, H = mock.size
    dw, dh = design.size
    src = [(0, 0), (dw, 0), (dw, dh), (0, dh)]
    warped = design.transform((W, H), Image.PERSPECTIVE, persp_coeffs(quad, src), Image.BICUBIC)
    m = np.asarray(mock).astype(np.float32) / 255.0
    lum = m @ np.array([0.299, 0.587, 0.114], np.float32)
    # kirisiklik golgesi: yerel parlakligin genel ortalamaya orani
    big = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 40))).astype(np.float32) / 255
    fine = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
    shade = np.clip(fine / np.maximum(big, 0.05), 0.55, 1.25)
    # kumasa gore hafif kaydirma (displacement)
    g = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(np.float32) / 255
    gy, gx = np.gradient(g)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    sx = np.clip(xx + gx * warp_px * 40, 0, W - 1).astype(np.int32)
    sy = np.clip(yy + gy * warp_px * 40, 0, H - 1).astype(np.int32)
    w = np.asarray(warped).astype(np.float32) / 255.0
    w = w[sy, sx]
    a = w[..., 3:4] * opacity
    ink = w[..., :3] * shade[..., None]
    # acik tisortte murekkep kumasla carpilir, koyuda ustune biner
    base_l = float(np.median(lum[w[..., 3] > 0.5])) if (w[..., 3] > 0.5).any() else 1.0
    if base_l > 0.55:
        ink = ink * np.clip(m / max(base_l, 0.3), 0, 1.05) ** 0.35
    out = m * (1 - a) + ink * a
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def load_mock(mk):
    """Mockup'i en az OUT boyuna buyutur, alanlari da ayni oranda olcekler (tasarim net kalsin)."""
    img = Image.open(os.path.join(T, "mockuplar", mk["dosya"])).convert("RGB")
    k = max(1.0, OUT / min(img.size))
    if k > 1:
        img = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    return img, [[(x * k, y * k) for x, y in q] for q in mk["alanlar"]]


def square(img, size=OUT):
    w, h = img.size
    s = min(w, h)
    img = img.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    return img.resize((size, size), Image.LANCZOS)


def badge(img, text="PERSONALIZED"):
    """Sag ust koseye kucuk yuvarlak rozet."""
    d = ImageDraw.Draw(img)
    r, cx, cy = 170, OUT - 210, 210
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(232, 62, 140))
    d.ellipse((cx - r + 16, cy - r + 16, cx + r - 16, cy + r - 16), outline=(255, 255, 255), width=6)
    d.text((cx, cy - 20), text, font=F("Anton-Regular.ttf", 52), fill="white", anchor="mm")
    d.text((cx, cy + 40), "YOUR TEXT", font=F("Inter-Bold.otf", 34), fill="white", anchor="mm")
    return img


# ------------------------------------------------------------ bilgi gorselleri
BG, INK, ACC = (252, 246, 240), (60, 40, 50), (232, 62, 140)


def title(d, text, y=110):
    d.text((OUT / 2, y), text, font=F("Pacifico-Regular.ttf", 120), fill=ACC, anchor="mm")


def how_to(sku, cfg, before, after):
    """'Nasil kisisellestirilir' gorseli: solda yer tutuculu, sagda dolu ornek."""
    img = Image.new("RGB", (OUT, OUT), BG)
    d = ImageDraw.Draw(img)
    title(d, "How to Personalize")
    for i, (im, lab) in enumerate([(before, "OUR DESIGN"), (after, "YOUR SHIRT")]):
        x = 110 + i * 920
        t = square(im, 860)
        img.paste(t, (x, 280))
        d.rounded_rectangle((x + 230, 1150, x + 630, 1230), 40, fill=ACC)
        d.text((x + 430, 1190), lab, font=F("Anton-Regular.ttf", 56), fill="white", anchor="mm")
    d.polygon([(1000, 650), (1040, 710), (1000, 770)], fill=ACC)
    steps = [
        "1  Choose your Style & Size",
        "2  Choose your Shirt Color",
        "3  Type in the personalization box:",
        "    " + cfg.get("ornek_metin", "Name / Age / Year"),
        "4  Add one shirt per person to your cart",
    ]
    y = 1320
    for s in steps:
        d.text((180, y), s, font=F("Inter-Bold.otf", 64), fill=INK)
        y += 120
    return img


def color_chart(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    img = Image.new("RGB", (OUT, OUT), BG)
    d = ImageDraw.Draw(img)
    title(d, "Shirt Colors")
    n = len(rows)
    cols = 5 if n > 12 else 4
    r = 130
    gx, gy = (OUT - 200) / cols, 330
    for i, row in enumerate(rows):
        cx = 100 + gx * (i % cols) + gx / 2
        cy = 330 + gy * (i // cols)
        hx = row["hex"].lstrip("#")
        col = tuple(int(hx[k:k + 2], 16) for k in (0, 2, 4))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col, outline=(200, 190, 185), width=5)
        d.text((cx, cy + r + 45), row["renk"], font=F("Inter-Bold.otf", 44), fill=INK, anchor="mm")
    return img


def size_chart(path, model):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    img = Image.new("RGB", (OUT, OUT), BG)
    d = ImageDraw.Draw(img)
    title(d, "Size Chart")
    d.text((OUT / 2, 260), model, font=F("Inter-Bold.otf", 60), fill=INK, anchor="mm")
    heads = list(rows[0].keys())
    cw = (OUT - 300) / len(heads)
    y0, rh = 400, 130
    for j, h in enumerate(heads):
        d.rectangle((150 + cw * j, y0, 150 + cw * (j + 1), y0 + rh), fill=ACC)
        d.text((150 + cw * j + cw / 2, y0 + rh / 2), h.upper(), font=F("Anton-Regular.ttf", 64), fill="white", anchor="mm")
    for i, row in enumerate(rows):
        y = y0 + rh * (i + 1)
        if i % 2 == 0:
            d.rectangle((150, y, OUT - 150, y + rh), fill=(245, 230, 232))
        for j, h in enumerate(heads):
            d.text((150 + cw * j + cw / 2, y + rh / 2), row[h], font=F("Inter-Bold.otf", 60), fill=INK, anchor="mm")
    d.text((OUT / 2, OUT - 120), "Measurements in inches, laid flat. Unisex fit.", font=F("Inter-Regular.otf", 52), fill=INK, anchor="mm")
    return img


# ------------------------------------------------------------ video
def video(images, out_path):
    """Ilk gorsellerden 12 sn'lik yavas yakinlasma videosu (sessiz, 1080x1080)."""
    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for i, p in enumerate(images[:3]):
            o = os.path.join(tmp, f"p{i}.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", p, "-vf",
                            "scale=2160:2160,zoompan=z='min(zoom+0.0009,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=120:s=1080x1080:fps=30",
                            "-t", "4", "-pix_fmt", "yuv420p", "-c:v", "libx264", o], check=True)
            parts.append(o)
        if len(parts) == 1:
            os.replace(parts[0], out_path)
            return
        inputs, filt, last, off = [], "", "[0:v]", 0
        for p in parts:
            inputs += ["-i", p]
        for i in range(1, len(parts)):
            off += 3.5
            filt += f"{last}[{i}:v]xfade=transition=fade:duration=0.5:offset={off}[v{i}];"
            last = f"[v{i}]"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", filt.rstrip(";"),
                        "-map", last, "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "23", out_path], check=True)


# ------------------------------------------------------------ ana akis
def load_json(p):
    return json.load(open(os.path.join(T, p), encoding="utf-8"))


VARSAYILAN_SIRA = [
    {"tip": "kapak", "rozet": True},
    "urun:tshirt", "urun:sweatshirt", "urun:hoodie",
    "grup:aile", "grup:etkinlik",
    "nasil", "renk", "beden",
]


def secici(mocks, idx):
    """urun:<tip> / grup:<tip> icin ic mockup secer; urunden urune donusumlu."""
    def sec(anahtar, deger):
        aday = sorted(n for n, m in mocks.items() if m.get("tur") == "ic" and m.get(anahtar) == deger)
        return aday[idx % len(aday)] if aday else None
    return sec


def build(sku, cfg, mocks, kapak=None, idx=0):
    sec = secici(mocks, idx)
    out_dir = os.path.join(KOK, sku)
    os.makedirs(out_dir, exist_ok=True)
    nd = lambda k: normalize_design(os.path.join(T, "tasarimlar", cfg[k])) if cfg.get(k) else None
    tas = nd("tasarim")
    ornek = nd("ornek") or tas
    # koyu tisortler icin acik renkli tasarim (varsa)
    tas_k = nd("tasarim_koyu") or tas
    ornek_k = nd("ornek_koyu") or tas_k
    pick = lambda mk, use_ornek: (ornek_k if use_ornek else tas_k) if mk.get("koyu") else (ornek if use_ornek else tas)
    files, n = [], 0

    def save(img):
        nonlocal n
        n += 1
        p = os.path.join(out_dir, f"{n}.jpg")
        img.convert("RGB").save(p, quality=90)
        files.append(p)
        return p

    placed = {}
    for item in cfg.get("gorseller") or VARSAYILAN_SIRA:
        kind = item if isinstance(item, str) else item["tip"]
        ekstra = {} if isinstance(item, str) else {k: v for k, v in item.items() if k != "tip"}
        if kind.startswith(("urun:", "grup:")):
            anahtar, deger = kind.split(":", 1)
            nm = sec(anahtar, deger)
            if not nm:
                print(sku, f"not: {kind} icin mockup yok, atlandi")
                continue
            item, kind = {"tip": "mockup:" + nm, **ekstra}, "mockup:" + nm
        if kind == "kapak":
            if not kapak:
                print(sku, "UYARI: bos kapak mockup'i kalmadi, atlandi")
                continue
            item = {"tip": "mockup:" + kapak, **({} if isinstance(item, str) else {k: v for k, v in item.items() if k != "tip"})}
            kind = item["tip"]
        if kind.startswith("mockup:"):
            name = kind.split(":", 1)[1]
            use_ornek = isinstance(item, dict) and item.get("ornek")
            mk = mocks[name]
            img, alanlar = load_mock(mk)
            for quad in alanlar:  # bir fotografta birden fazla tisort olabilir
                img = place(img, pick(mk, use_ornek), quad, warp_px=6 if (quad[1][0] - quad[0][0]) > 500 else 0)
            img = square(img)
            if isinstance(item, dict) and item.get("rozet"):
                img = badge(img)
            placed[(name, bool(use_ornek))] = img
            save(img)
        elif kind == "nasil":
            nm = cfg.get("nasil_mockup") or next(n for n, m in mocks.items() if m.get("tur") == "ic")
            mk = mocks[nm]
            base, alanlar = load_mock(mk)
            b, a = base.copy(), base.copy()
            for q in alanlar:
                b = place(b, pick(mk, False), q)
                a = place(a, pick(mk, True), q)
            save(how_to(sku, cfg, b, a))
        elif kind == "renk":
            save(color_chart(os.path.join(T, "tablolar", cfg.get("renk_tablosu", "renkler.csv"))))
        elif kind == "beden":
            save(size_chart(os.path.join(T, "tablolar", cfg.get("beden_tablosu", "bedenler.csv")), cfg.get("model", "")))
    # eski fazla dosyalari temizle
    for f in os.listdir(out_dir):
        if f.endswith(".jpg") and f[:-4].isdigit() and int(f[:-4]) > n:
            os.remove(os.path.join(out_dir, f))
    if cfg.get("video", True):
        video(files, os.path.join(out_dir, "video.mp4"))
    print(sku, n, "gorsel")


def main(args):
    urunler = load_json("urunler.json")
    mocks = load_json("mockuplar.json")
    # kapaklar: her urune farkli bir kapak; sirayla tisort / sweatshirt donusumlu
    havuz = sorted(n for n, m in mocks.items() if m.get("tur") == "kapak")
    skus = [k for k in urunler if not k.startswith("_")]
    kapak = {k: urunler[k]["kapak"] for k in skus if urunler[k].get("kapak")}
    bos = [n for n in havuz if n not in kapak.values()]
    for i, k in enumerate(skus):
        if k in kapak or not bos:
            continue
        ister = "tshirt" if i % 2 == 0 else "sweatshirt"
        uygun = [n for n in bos if mocks[n].get("urun") == ister] or bos
        kapak[k] = uygun[0]
        bos.remove(uygun[0])
    for i, sku in enumerate(skus):
        if args and sku not in args:
            continue
        build(sku, urunler[sku], mocks, kapak.get(sku), i)


if __name__ == "__main__":
    main(sys.argv[1:])
