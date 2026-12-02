#!/usr/bin/env python3
"""tisort/dm/cikti altindaki ham mockuplara 'PERSONALIZED' rozeti ekler, sonucu tisort/dm/ilan altina yazar.
Kullanim: python3 tisort/araclar/rozet.py [SKU ...]  (bos birakilirsa hepsi)"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
KOK = os.path.join(os.path.dirname(__file__), "..", "dm")
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
KIRMIZI, KREM = (168, 28, 36), (250, 244, 230)

def rozet(cap):
    s = 4
    D = cap * s
    r = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(r)
    d.ellipse((0, 0, D - 1, D - 1), fill=KREM)
    k = int(D * 0.035)
    d.ellipse((k, k, D - 1 - k, D - 1 - k), fill=KIRMIZI)
    k2 = int(D * 0.075)
    d.ellipse((k2, k2, D - 1 - k2, D - 1 - k2), outline=KREM, width=max(2, int(D * 0.008)))
    def yaz(metin, boy, y, aralik=0):
        f = ImageFont.truetype(FONT, int(D * boy))
        w = sum(d.textlength(c, font=f) for c in metin) + aralik * (len(metin) - 1)
        x = (D - w) / 2
        for c in metin:
            d.text((x, y), c, font=f, fill=KREM)
            x += d.textlength(c, font=f) + aralik
    yaz("PERSONALIZED", 0.098, D * 0.40, D * 0.004)
    yaz(os.environ.get("ROZET_ALT","ADD YOUR TEXT"), 0.058, D * 0.545, D * 0.008)
    d.line((D * 0.3, D * 0.345, D * 0.7, D * 0.345), fill=KREM, width=max(2, int(D * 0.008)))
    return r.resize((cap, cap), Image.LANCZOS).rotate(10, resample=Image.BICUBIC, expand=True)

def main():
    skular = sys.argv[1:] or sorted(os.listdir(os.path.join(KOK, "cikti")))
    for sku in skular:
        os.makedirs(os.path.join(KOK, "ilan", sku), exist_ok=True)
        for f in sorted(glob.glob(os.path.join(KOK, "cikti", sku, "*.jpg"))):
            im = Image.open(f).convert("RGB")
            W = im.width
            r = rozet(int(W * 0.25))
            im.paste(r, (W - r.width - int(W * 0.035), int(W * 0.035)), r)
            im.save(os.path.join(KOK, "ilan", sku, os.path.basename(f)), quality=92)
        print(sku)
main()
