# HeppyBirthday Pinterest pin görselleri (1000x1500, 2:3) ve toplu yükleme CSV'si.
# Çalıştırma: python3 pinterest/pin_uret.py   (repo kökünden)
import csv, json, datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

KOK = Path(__file__).resolve().parent.parent
ILAN = KOK / "tisort/dm/ilan"
FONT = KOK / "tisort/fonts"
CIKTI = KOK / "pinterest/pins"
CIKTI.mkdir(parents=True, exist_ok=True)
RAW = "https://raw.githubusercontent.com/ankavasoglu/etsy-gorseller/{dal}/pinterest/pins/{ad}"
DAL = "claude/project-thread-udnyza"

KIRMIZI = (163, 28, 40)
KREM = (250, 244, 235)
YESIL = (24, 74, 52)
KOYU = (40, 30, 30)

veri = json.loads((KOK / "pinterest/pinler.json").read_text(encoding="utf-8"))


def f(ad, boy):
    return ImageFont.truetype(str(FONT / ad), boy)


def ortala(d, y, metin, font, renk, gen=1000):
    w = d.textlength(metin, font=font)
    d.text(((gen - w) / 2, y), metin, font=font, fill=renk)


def sigdir(d, metin, ad, boy, maxw):
    while d.textlength(metin, font=f(ad, boy)) > maxw and boy > 30:
        boy -= 2
    return f(ad, boy)


def kare(yol, boy):
    return Image.open(yol).convert("RGB").resize((boy, boy), Image.LANCZOS)


def pin(sku, tur, ust, alt, ad):
    c = Image.new("RGB", (1000, 1500), KREM)
    d = ImageDraw.Draw(c)
    # üst bant
    d.rectangle([0, 0, 1000, 250], fill=KIRMIZI if tur == "tek" else YESIL)
    satirlar = ust.split("|")
    if len(satirlar) == 1:
        fo = sigdir(d, satirlar[0], "Anton-Regular.ttf", 120, 920)
        ortala(d, 125 - fo.size * 0.68, satirlar[0], fo, KREM)
    else:
        for i, s in enumerate(satirlar[:2]):
            fo = sigdir(d, s, "Anton-Regular.ttf", 96, 920)
            ortala(d, 18 + i * 112, s, fo, KREM)
    # orta görsel
    resimler = sorted((ILAN / sku).glob("*.jpg"))
    if tur == "tek":
        c.paste(kare(resimler[0], 1000), (0, 250))
    else:
        sec = [resimler[i] for i in (1, 2, 4, 3) if i < len(resimler)]
        while len(sec) < 4:
            sec.append(resimler[0])
        for i, r in enumerate(sec):
            c.paste(kare(r, 496), ((i % 2) * 504, 250 + (i // 2) * 504))
    # alt bant
    d.rectangle([0, 1250, 1000, 1500], fill=KREM)
    fo = sigdir(d, alt, "Inter-Bold.otf", 46, 920)
    ortala(d, 1282, alt, fo, KOYU)
    ortala(d, 1350, "Personalized for you  •  Ships in 1-3 days", f("Inter-Regular.otf", 34), KOYU)
    ortala(d, 1408, "HeppyBirthday on Etsy", f("Pacifico-Regular.ttf", 44), KIRMIZI)
    c.save(CIKTI / ad, quality=90)


satirlar = []
baslangic = datetime.datetime(2026, 12, 2)
saatler = ["15:00:00", "20:00:00", "01:00:00"]  # UTC: ABD orta saatiyle 09:00, 14:00, 19:00 (kullanıcı: günde 3 pin)
sira = []
for u in veri["urunler"]:
    for i, p in enumerate(u["pinler"]):
        ad = f'{u["sku"].lower()}-{"a" if i == 0 else "b"}.jpg'
        pin(u["sku"], "tek" if i == 0 else "kolaj", p["ust"], p["alt"], ad)
        sira.append((i, u, p, ad))
# kullanıcı 2026-12-02: önce mutfak önlükleri (8 pin), sonra tişörtlerin A pinleri, sonra B pinleri
sira.sort(key=lambda x: (not x[1]["sku"].startswith("H2-AP"), x[0]))
for n, (i, u, p, ad) in enumerate(sira):
    # 0. pin 2 Aralık'ta hemen yayınlandı; 1-27 3-11 Aralık, günde 3
    k = max(n - 1, 0)
    gun = datetime.datetime(2026, 12, 3) + datetime.timedelta(days=k // 3)
    if k % 3 == 2:
        gun += datetime.timedelta(days=1)
    tarih = gun.strftime("%Y-%m-%dT") + saatler[k % 3]
    satirlar.append({
        "Title": p["baslik"][:100],
        "Media URL": RAW.format(dal=DAL, ad=ad),
        "Pinterest board": u["pano"],
        "Thumbnail": "",
        "Description": p["aciklama"][:500],
        "Link": f'https://www.etsy.com/listing/{u["listing"]}',
        "Publish date": tarih,
        "Keywords": p["anahtar"],
    })

with open(KOK / "pinterest/pinterest-toplu-yukleme.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(satirlar[0].keys()))
    w.writeheader()
    w.writerows(satirlar)
print(len(satirlar), "pin")
