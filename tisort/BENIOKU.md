# Tişört ilan görselleri (otomatik)

`tisort/` altına dosya yüklendiğinde GitHub Action (`Tisort ilan gorselleri`) çalışır ve
her ürün için repo kökünde `<SKU>/1.jpg, 2.jpg ...` (2000x2000) ve `video.mp4` üretir.
Etsy taslağı bu dosyaları raw.githubusercontent.com adresinden çeker (H1-20 yöntemi).

## Klasörler
- `tasarimlar/` : Canva'dan şeffaf PNG. Her tasarım için iki dosya: yer tutuculu (YOUR NAME HERE) ve dolu örnek (EMMA).
- `mockuplar/` : boş tişört fotoğrafları (kare). `mockuplar.json` her fotoğrafta baskı alanının 4 köşesini tutar
  (sol-üst, sağ-üst, sağ-alt, sol-alt; piksel). Bir fotoğrafta birden fazla tişört varsa birden fazla alan yazılır.
- `tablolar/` : `renkler.csv` (renk,hex) ve `bedenler.csv` (tedarikçi listesinden doldurulacak; şu an ÖRNEK).
- `urunler.json` : ürün başına hangi tasarım, hangi görseller ve sırası.

## Görsel tipleri (urunler.json → gorseller)
- `{"tip": "mockup:<ad>"}` yer tutuculu tasarım o fotoğrafa yerleşir; `"ornek": true` dolu örneği koyar; `"rozet": true` köşeye PERSONALIZED rozeti.
- `"nasil"` : "How to Personalize" görseli (önce/sonra + adımlar)
- `"renk"` / `"beden"` : renk ve beden tabloları

## Yerel çalıştırma
    pip install pillow numpy   # ffmpeg de gerekli
    python3 tisort/araclar/uret.py H2-TS01-BDAY

`H2-TS-TEST` deneme ürünüdür; gerçek mockup ve tasarımlar gelince silinecek.

## Kapak kuralı
`mockuplar.json`'da `"tur": "kapak"` olan fotoğraflar kapak havuzudur. Her ürüne havuzdan
farklı bir kapak otomatik atanır (vitrinde iki ilan aynı görünmez). Elle seçmek için ürüne
`"kapak": "k03"` yazılır. `"tur": "ic"` fotoğraflar iç görsellerdir, ilanlar arasında tekrar edebilir.
Koyu tişörtler (`"koyu": true`) için ürünün `tasarim_koyu` dosyası (açık renkli yazı) kullanılır.

## Sabit sıra (urunler.json'da "gorseller" yazılmazsa)
kapak (tişört/sweatshirt dönüşümlü) → urun:tshirt → urun:sweatshirt → urun:hoodie → grup:aile → grup:etkinlik → nasil → renk → beden.
İç mockup'lar `mockuplar.json`'da `"urun"` ya da `"grup"` etiketiyle seçilir, birden fazla varsa ürünler arasında dönüşümlü kullanılır.

## Yerleşim standardı
Tek tişörtlü mockuplarda baskı alanı `mockuplar.json` içindeki `olcu` değerlerinden hesaplanır (yaka merkezi x, yaka altı y, gövde genişliği): tasarım genişliği = gövde genişliğinin %50'si, tasarımın üstü = yaka altı + gövde genişliğinin %10'u, yaka merkezine ortalı. Yeni mockup eklerken önce bu üç ölçüyü yaz, `alanlar`ı aynı formülle üret.
