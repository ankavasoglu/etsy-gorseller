#!/usr/bin/env python3
"""Musteri fotografi / logosunu baskiya hazirlar.

Girdi : tisort/siparisler/<SIPARIS>/girdi.(png|jpg|jpeg|webp|heic)
        istege bagli ayar.json: {"arka_plan_sil": true, "genislik_inc": 11, "konum": "orta|cep"}
Cikti : tisort/siparisler/<SIPARIS>/baski.png   4500x5400 seffaf, 300 dpi, sRGB
        tisort/siparisler/<SIPARIS>/onizleme.jpg beyaz ve siyah zeminde kontrol
        tisort/siparisler/<SIPARIS>/rapor.txt    efektif dpi ve uyarilar

Adimlar: EXIF dondurme -> sRGB -> (arka plan silme, rembg) -> kenar kirpma ->
         gerekirse yapay zeka ile buyutme (FSRCNN x4, yoksa Lanczos) -> 300 dpi baski alanina oturtma.
Kullanim: python3 tisort/araclar/foto_duzelt.py [SIPARIS ...]   (bos = baski.png'si olmayanlar)
"""
import glob, io, json, os, sys
from PIL import Image, ImageCms, ImageOps

try:  # iPhone HEIC fotograflari
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass

T = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIP = os.path.join(T, "siparisler")
MODEL = os.path.join(T, "araclar", "modeller", "FSRCNN_x4.pb")
W, H, DPI = 4500, 5400, 300  # 15 x 18 inc baski alani


def to_srgb(img):
    icc = img.info.get("icc_profile")
    if icc:
        try:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            img = ImageCms.profileToProfile(img, src, ImageCms.createProfile("sRGB"), outputMode="RGBA" if "A" in img.getbands() else "RGB")
        except Exception:
            pass
    return img.convert("RGBA")


def remove_bg(img):
    try:
        from rembg import remove
    except ImportError:
        return img, "rembg kurulu degil, arka plan silinmedi"
    return remove(img), None


def upscale(img, factor):
    """factor > 1 ise buyutur; FSRCNN varsa onu, yoksa Lanczos kullanir."""
    if factor <= 1.05:
        return img, "buyutme gerekmedi"
    try:
        import cv2, numpy as np
        if os.path.exists(MODEL) and factor >= 1.5 and max(img.size) * 4 <= 12000:
            sr = cv2.dnn_superres.DnnSuperResImpl_create()
            sr.readModel(MODEL)
            sr.setModel("fsrcnn", 4)
            rgb = np.asarray(img.convert("RGB"))[:, :, ::-1]
            up = sr.upsample(rgb)[:, :, ::-1]
            a = img.getchannel("A").resize((up.shape[1], up.shape[0]), Image.LANCZOS)
            out = Image.fromarray(up.copy()).convert("RGBA")
            out.putalpha(a)
            img, how = out, "yapay zeka (FSRCNN x4) + Lanczos"
        else:
            how = "Lanczos (model yok veya gerek yok)"
    except Exception as e:
        how = f"Lanczos ({type(e).__name__})"
    return img, how


def process(sdir):
    files = [f for f in glob.glob(os.path.join(sdir, "girdi.*"))]
    if not files:
        return
    ayar = {"arka_plan_sil": True, "genislik_inc": 11, "konum": "orta"}
    if os.path.exists(os.path.join(sdir, "ayar.json")):
        ayar.update(json.load(open(os.path.join(sdir, "ayar.json"))))
    notes = []
    img = Image.open(files[0])
    img = ImageOps.exif_transpose(img)
    img = to_srgb(img)
    orig = img.size
    if ayar["arka_plan_sil"]:
        img, n = remove_bg(img)
        if n:
            notes.append(n)
    bbox = img.getchannel("A").getbbox()
    if bbox:
        img = img.crop(bbox)
    # hedef boyut: istenen genislik (inc), baski alanina sigacak sekilde
    target_w = min(int(ayar["genislik_inc"] * DPI), W)
    if ayar["konum"] == "cep":
        target_w = min(int(3.5 * DPI), W)
    s = min(target_w / img.width, (H * 0.9) / img.height)
    eff_dpi = DPI / s if s > 0 else DPI
    img, how = upscale(img, s)
    s2 = min(target_w / img.width, (H * 0.9) / img.height)
    img = img.resize((max(1, int(img.width * s2)), max(1, int(img.height * s2))), Image.LANCZOS)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if ayar["konum"] == "cep":
        canvas.alpha_composite(img, (int(W * 0.62), int(H * 0.05)))
    else:
        canvas.alpha_composite(img, ((W - img.width) // 2, int(H * 0.04)))
    canvas.save(os.path.join(sdir, "baski.png"), dpi=(DPI, DPI))
    # onizleme: beyaz ve siyah zemin
    pv = Image.new("RGB", (1800, 1080), "white")
    small = canvas.resize((900, 1080), Image.LANCZOS)
    dark = Image.new("RGBA", (900, 1080), (25, 25, 25, 255))
    dark.alpha_composite(small)
    light = Image.new("RGBA", (900, 1080), (255, 255, 255, 255))
    light.alpha_composite(small)
    pv.paste(light.convert("RGB"), (0, 0))
    pv.paste(dark.convert("RGB"), (900, 0))
    pv.save(os.path.join(sdir, "onizleme.jpg"), quality=88)
    if eff_dpi < 150:
        durum = "UYARI: cozunurluk dusuk; musteriden daha buyuk/net dosya isteyin"
    elif eff_dpi < 250:
        durum = "ORTA: baski kabul edilebilir, buyutme uygulandi"
    else:
        durum = "IYI: cozunurluk yeterli"
    rapor = [
        f"girdi: {os.path.basename(files[0])} {orig[0]}x{orig[1]} px",
        f"baski genisligi: {img.width / DPI:.1f} inc, konum: {ayar['konum']}",
        f"orijinal dosyanin efektif cozunurlugu: {eff_dpi:.0f} dpi",
        f"buyutme: {how}",
        durum,
    ] + notes
    open(os.path.join(sdir, "rapor.txt"), "w").write("\n".join(rapor) + "\n")
    print(os.path.basename(sdir), "|", durum)


def main(args):
    dirs = sorted(d for d in glob.glob(os.path.join(SIP, "*")) if os.path.isdir(d))
    for d in dirs:
        name = os.path.basename(d)
        if args and name not in args:
            continue
        if not args and os.path.exists(os.path.join(d, "baski.png")):
            continue
        process(d)


if __name__ == "__main__":
    main(sys.argv[1:])
