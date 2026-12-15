"""
Markdown raporlarını PDF'e çevirir.

Kaynak : docs/raporlar/*.md
Çıktı  : docs/raporlar/*.pdf

Çalıştırma:  python scripts/rapor_olustur.py

Raporlarda üç özel işaret kullanılır:

1) Ekran görüntüsü:  [[EKRAN: dosya_adi.png | Açıklama]]
2) Görsel / şekil:   [[RESIM: dosya_adi.png | Açıklama]]
   - Dosya docs/raporlar/gorseller/ klasöründe varsa PDF'e resim olarak girer.
   - Yoksa PDF'te "eklenecek" yazan kesik çizgili bir kutu görünür.

3) Tarih:  {{TARIH}}
   - docs/raporlar/tarihler.json dosyasından okunur. Örnek içerik:
       {"hafta1_rapor": "01.12.2026 - 05.12.2026", "hafta2_rapor": "08.12.2026 - 12.12.2026"}
   - Dosya veya anahtar yoksa boş bir tarih alanı görünür.
"""

import html
import io
import json
import re
import sys
from pathlib import Path

import markdown
import pymupdf

PROJE = Path(__file__).resolve().parent.parent
RAPOR_KLASORU = PROJE / "docs" / "raporlar"
RESIM_KLASORU = RAPOR_KLASORU / "gorseller"
FONT_KLASORU = Path(r"C:\Windows\Fonts")

BOS_TARIH = "......./......./............ - ......./......./............"

CSS = """
@font-face { font-family: Rapor; src: url(arial.ttf); }
@font-face { font-family: Rapor; font-weight: bold; src: url(arialbd.ttf); }
@font-face { font-family: Rapor; font-style: italic; src: url(ariali.ttf); }
@font-face { font-family: RaporKod; src: url(cour.ttf); }
@font-face { font-family: RaporKod; font-weight: bold; src: url(courbd.ttf); }

body { font-family: Rapor; font-size: 10.5pt; line-height: 1.35; color: #222222; }
h1 { font-size: 19pt; color: #1f3a5f; margin-bottom: 4pt; }
h2 { font-size: 13.5pt; color: #1f3a5f; margin-top: 14pt; margin-bottom: 4pt; page-break-after: avoid; }
h3 { font-size: 11.5pt; color: #333333; margin-top: 10pt; margin-bottom: 3pt; page-break-after: avoid; }
p  { margin-top: 3pt; margin-bottom: 5pt; }
li { margin-bottom: 2pt; }
code, pre { font-family: RaporKod; font-size: 8.5pt; }
pre { background-color: #f2f2f2; padding: 5pt; page-break-inside: avoid; }
table { border-collapse: collapse; margin-top: 4pt; margin-bottom: 6pt; page-break-inside: avoid; }
th { border: 1px solid #666666; padding: 3pt; text-align: left; font-weight: bold; }
td { border: 1px solid #999999; padding: 3pt; }
.eksik { border: 1px dashed #888888; background-color: #fafafa; padding: 14pt;
         text-align: center; color: #666666; margin-top: 4pt; margin-bottom: 4pt; }
.alt { font-size: 9pt; color: #555555; text-align: center; margin-bottom: 8pt; }
"""


def tarihleri_oku() -> dict:
    yol = RAPOR_KLASORU / "tarihler.json"
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}


def ozel_isaretleri_cevir(metin: str, rapor_adi: str, tarihler: dict) -> str:
    """{{TARIH}}, [[EKRAN: ...]] ve [[RESIM: ...]] işaretlerini HTML'e çevirir."""
    metin = metin.replace("{{TARIH}}", tarihler.get(rapor_adi, BOS_TARIH))

    def gorsel(eslesme):
        tur = eslesme.group(1)
        dosya, aciklama = (parca.strip() for parca in eslesme.group(2).split("|", 1))
        aciklama = html.escape(aciklama)
        genislik = 495 if tur == "RESIM" else 440  # şekiller sayfa genişliğini kullanır
        if (RESIM_KLASORU / dosya).exists():
            return (
                f'\n\n<p style="text-align:center"><img src="{dosya}" width="{genislik}"/></p>\n'
                f'<p class="alt">Şekil: {aciklama}</p>\n\n'
            )
        etiket = "Ekran görüntüsü" if tur == "EKRAN" else "Görsel"
        return f'\n\n<div class="eksik">{etiket} eklenecek: {aciklama}</div>\n\n'

    return re.sub(r"\[\[(EKRAN|RESIM):\s*(.+?)\]\]", gorsel, metin)


def pdf_yap(md_yolu: Path, tarihler: dict) -> Path:
    metin = ozel_isaretleri_cevir(md_yolu.read_text(encoding="utf-8"), md_yolu.stem, tarihler)
    govde = markdown.markdown(metin, extensions=["tables", "fenced_code", "nl2br"])

    arsiv = pymupdf.Archive(str(FONT_KLASORU))
    if RESIM_KLASORU.exists():
        arsiv.add(pymupdf.Archive(str(RESIM_KLASORU)))

    cikti = md_yolu.with_suffix(".pdf")
    kagit = pymupdf.paper_rect("a4")
    alan = kagit + (50, 50, -50, -60)

    hikaye = pymupdf.Story(html=f"<html><body>{govde}</body></html>", user_css=CSS, archive=arsiv)
    bellek = io.BytesIO()  # geçici dosya yerine bellekte çalış (Windows dosyayı kilitliyor)
    yazici = pymupdf.DocumentWriter(bellek)
    devam = 1
    while devam:
        cihaz = yazici.begin_page(kagit)
        devam, _ = hikaye.place(alan)
        hikaye.draw(cihaz)
        yazici.end_page()
    yazici.close()

    # Sayfa numaralarını ekle
    belge = pymupdf.open("pdf", bellek.getvalue())
    toplam = len(belge)
    for numara, sayfa in enumerate(belge, 1):
        sayfa.insert_font(fontname="arial", fontfile=str(FONT_KLASORU / "arial.ttf"))
        kutu = pymupdf.Rect(0, kagit.height - 40, kagit.width, kagit.height - 20)
        sayfa.insert_textbox(kutu, f"{numara} / {toplam}", fontname="arial", fontsize=9, align=1, color=(0.4, 0.4, 0.4))
    try:
        belge.subset_fonts()  # yazı tipinin sadece kullanılan harflerini tut (dosya boyutu çok düşer)
    except Exception as hata:
        print(f"[UYARI] Yazı tipi küçültülemedi, dosya büyük kalabilir: {hata}")
    belge.save(str(cikti), garbage=4, deflate=True)
    belge.close()
    return cikti


def main() -> None:
    tarihler = tarihleri_oku()
    raporlar = sorted(RAPOR_KLASORU.glob("hafta*.md"))
    if "--taslak" in sys.argv:  # taslak raporları da üret
        raporlar += sorted((RAPOR_KLASORU / "taslak").glob("hafta*.md"))
    if not raporlar:
        raise SystemExit(f"Rapor bulunamadı: {RAPOR_KLASORU}")
    for yol in raporlar:
        print(f"Oluşturuldu: {pdf_yap(yol, tarihler).relative_to(PROJE)}")


if __name__ == "__main__":
    main()
