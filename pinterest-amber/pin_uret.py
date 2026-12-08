# AmberNookGifts Pinterest pin görselleri (1000x1500, 2:3) ve toplu yükleme CSV'si.
# Çalıştırma: python3 pinterest-amber/pin_uret.py KAYNAK_KOK [BASLANGIC_TARIHI]
#   KAYNAK_KOK: ilan görsellerinin olduğu repo kopyası (H1-*/ ve tisort/dm/ilan/H2-*/ klasörleri,
#   dal claude/project-thread-77mmek). Tarih: ilk pin günü, YYYY-MM-DD (varsayılan 2026-12-09).
import csv, json, sys, datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BU = Path(__file__).resolve().parent
KAYNAK = Path(sys.argv[1]).resolve()
BAS = datetime.date.fromisoformat(sys.argv[2] if len(sys.argv) > 2 else "2026-12-09")
FONT = KAYNAK / "tisort/fonts"
CIKTI = BU / "pins"
CIKTI.mkdir(exist_ok=True)
RAW = "https://raw.githubusercontent.com/ankavasoglu/etsy-gorseller/claude/project-thread-qqy2nk/pinterest-amber/pins/{ad}"

AMBER = (168, 98, 30)
KAHVE = (92, 58, 33)
KREM = (250, 244, 235)
KOYU = (52, 38, 28)

veri = json.loads((BU / "pinler.json").read_text(encoding="utf-8"))


def f(ad, boy):
    return ImageFont.truetype(str(FONT / ad), boy)


def ortala(d, y, metin, font, renk):
    d.text(((1000 - d.textlength(metin, font=font)) / 2, y), metin, font=font, fill=renk)


def sigdir(d, metin, ad, boy, maxw):
    while d.textlength(metin, font=f(ad, boy)) > maxw and boy > 30:
        boy -= 2
    return f(ad, boy)


def kare(yol, boy):
    return Image.open(yol).convert("RGB").resize((boy, boy), Image.LANCZOS)


def klasor(sku):
    if sku.startswith("H2-"):
        return KAYNAK / "tisort/dm/ilan" / sku
    return KAYNAK / sku


def pin(sku, tur, ust, alt, ad):
    tisort = sku.startswith("H2-")
    c = Image.new("RGB", (1000, 1500), KREM)
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, 1000, 250], fill=AMBER if tur == "tek" else KAHVE)
    s = ust.split("|")
    if len(s) == 1:
        fo = sigdir(d, s[0], "Anton-Regular.ttf", 120, 920)
        ortala(d, 125 - fo.size * 0.68, s[0], fo, KREM)
    else:
        for i, x in enumerate(s[:2]):
            fo = sigdir(d, x, "Anton-Regular.ttf", 96, 920)
            ortala(d, 18 + i * 112, x, fo, KREM)
    resimler = sorted(klasor(sku).glob("*.jpg"), key=lambda p: int(p.stem))
    if tur == "tek":
        c.paste(kare(resimler[0], 1000), (0, 250))
    else:
        sec = [resimler[i] for i in (1, 2, 4, 3) if i < len(resimler)]
        while len(sec) < 4:
            sec.append(resimler[0])
        for i, r in enumerate(sec):
            c.paste(kare(r, 496), ((i % 2) * 504, 250 + (i // 2) * 504))
    d.rectangle([0, 1250, 1000, 1500], fill=KREM)
    ortala(d, 1282, alt, sigdir(d, alt, "Inter-Bold.otf", 46, 920), KOYU)
    alt2 = "Personalized for you  •  Ships in 1-3 days" if tisort else "Color matched  •  Gift ready  •  Ships in 1-3 days"
    ortala(d, 1350, alt2, sigdir(d, alt2, "Inter-Regular.otf", 34, 920), KOYU)
    ortala(d, 1408, "AmberNookGifts on Etsy", f("Pacifico-Regular.ttf", 44), AMBER)
    c.save(CIKTI / ad, quality=90)


sira = []
for u in veri["urunler"]:
    if not u.get("yayinda"):
        continue
    for i, p in enumerate(u["pinler"]):
        ad = f'{u["sku"].lower()}-{"a" if i == 0 else "b"}.jpg'
        pin(u["sku"], "tek" if i == 0 else "kolaj", p["ust"], p["alt"], ad)
        sira.append((i, u, p, ad))

# Önce her ilanın A pini (tişört ve set dönüşümlü), sonra B pinleri. Günde 3 pin: 09:00, 14:00, 19:00 CT.
A = [x for x in sira if x[0] == 0]
B = [x for x in sira if x[0] == 1]
def karistir(liste):
    t = [x for x in liste if x[1]["sku"].startswith("H2-")]
    s = [x for x in liste if not x[1]["sku"].startswith("H2-")]
    out = []
    while t or s:
        if t: out.append(t.pop(0))
        if s: out.append(s.pop(0))
        if s: out.append(s.pop(0))
    return out
sira = karistir(A) + karistir(B)
saatler = ["15:00:00", "20:00:00", "01:00:00"]  # UTC = 09:00, 14:00, 19:00 CT
satirlar = []
for n, (i, u, p, ad) in enumerate(sira):
    gun = BAS + datetime.timedelta(days=n // 3 + (1 if n % 3 == 2 else 0))
    satirlar.append({
        "Title": p["baslik"][:100],
        "Media URL": RAW.format(ad=ad),
        "Pinterest board": veri["panolar"][u["pano"]],
        "Thumbnail": "",
        "Description": (p["aciklama"] + " Shop: AmberNookGifts on Etsy.")[:500],
        "Link": f'https://www.etsy.com/listing/{u["listing"]}',
        "Publish date": gun.isoformat() + "T" + saatler[n % 3],
        "Keywords": p["anahtar"],
    })
with open(BU / "pinterest-toplu-yukleme.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(satirlar[0].keys()))
    w.writeheader()
    w.writerows(satirlar)
print(len(satirlar), "pin")
