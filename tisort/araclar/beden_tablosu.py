#!/usr/bin/env python3
"""HeppyBirthday beden tablosu (unisex tisort, Bella+Canvas 3001 olculeri; gorselde marka adi gecmez)."""
from PIL import Image, ImageDraw, ImageFont
B = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; R = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
S = 2000; KREM = (247, 241, 228); YESIL = (27, 77, 46); KIRMIZI = (168, 28, 36); GRI = (60, 60, 60)
SATIR = [("XS", 16.5, 27), ("S", 18, 28), ("M", 20, 29), ("L", 22, 30), ("XL", 24, 31), ("2XL", 26, 32),
         ("3XL", 28, 33), ("4XL", 30, 34), ("5XL", 32, 35)]
im = Image.new("RGB", (S, S), KREM); d = ImageDraw.Draw(im)
f = lambda p, n: ImageFont.truetype(p, n)
def orta(t, y, font, renk, x=S / 2): d.text((x, y), t, font=font, fill=renk, anchor="mt")
orta("SIZE CHART", 90, f(B, 150), YESIL)
orta("UNISEX T-SHIRT  ·  MEASURED FLAT, IN INCHES", 270, f(R, 46), GRI)
# tisort cizimi (sol)
tx, ty, tw, th = 150, 520, 640, 800
govde = [(tx + 170, ty), (tx + 250, ty + 40), (tx + 390, ty + 40), (tx + 470, ty), (tx + tw, ty + 110), (tx + tw - 80, ty + 270),
         (tx + 520, ty + 220), (tx + 520, ty + th), (tx + 120, ty + th), (tx + 120, ty + 220), (tx + 80, ty + 270), (tx, ty + 110)]
d.polygon(govde, fill=(255, 255, 255), outline=YESIL); d.line(govde + [govde[0]], fill=YESIL, width=8, joint="curve")
def ok(a, b, etiket, kay=0):
    d.line([a, b], fill=KIRMIZI, width=7)
    for p, q in ((a, b), (b, a)):
        dx, dy = (q[0] - p[0]), (q[1] - p[1]); n = (dx * dx + dy * dy) ** .5; ux, uy = dx / n, dy / n
        d.polygon([p, (p[0] + ux * 30 - uy * 16, p[1] + uy * 30 + ux * 16), (p[0] + ux * 30 + uy * 16, p[1] + uy * 30 - ux * 16)], fill=KIRMIZI)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + kay
    ff = f(B, 44); w = d.textlength(etiket, font=ff)
    d.rounded_rectangle((mx - w / 2 - 22, my - 36, mx + w / 2 + 22, my + 36), 14, fill=(255, 255, 255), outline=KIRMIZI, width=4)
    d.text((mx, my), etiket, font=ff, fill=KIRMIZI, anchor="mm")
ok((tx + 320, ty + 60), (tx + 320, ty + th - 15), "LENGTH", 170)
ok((tx + 135, ty + 300), (tx + 505, ty + 300), "WIDTH")
# tablo (sag)
x0, y0, w, h = 930, 470, 930, 96
kol = [x0 + 150, x0 + 480, x0 + 780]
d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 18, fill=YESIL)
for t, x in zip(("SIZE", "WIDTH", "LENGTH"), kol): d.text((x, y0 + h / 2), t, font=f(B, 46), fill=KREM, anchor="mm")
def s(v): return ('%g' % v) + '"'
for i, (b, en, boy) in enumerate(SATIR):
    y = y0 + h * (i + 1)
    if i % 2 == 0: d.rectangle((x0, y, x0 + w, y + h), fill=(255, 255, 255))
    d.text((kol[0], y + h / 2), b, font=f(B, 50), fill=YESIL, anchor="mm")
    d.text((kol[1], y + h / 2), s(en), font=f(R, 50), fill=GRI, anchor="mm")
    d.text((kol[2], y + h / 2), s(boy), font=f(R, 50), fill=GRI, anchor="mm")
d.rounded_rectangle((x0, y0, x0 + w, y0 + h * (len(SATIR) + 1)), 18, outline=YESIL, width=5)
orta("Width: armpit to armpit  ·  Length: top of shoulder to bottom hem", 1540, f(R, 44), GRI)
orta("Unisex fit. For a relaxed look order your usual size; size down for a closer fit.", 1610, f(R, 44), GRI)
orta("Measurements may vary by up to 1 inch.", 1680, f(R, 44), GRI)
d.line((S / 2 - 260, 1790, S / 2 + 260, 1790), fill=KIRMIZI, width=5)
orta("HeppyBirthday", 1820, f(B, 70), KIRMIZI)
im.save("tisort/tablolar/beden-tablosu-tisort.jpg", quality=93)
