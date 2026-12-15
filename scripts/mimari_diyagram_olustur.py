"""
Rapor için mimari diyagramı (PNG) üretir.

Çıktı: docs/raporlar/gorseller/mimari_diyagrami.png
Çalıştırma:  python scripts/mimari_diyagram_olustur.py

Yeşil kutular yazılmış modülleri, gri kutular henüz yazılmamış modülleri gösterir.
Bir modülü yazınca aşağıdaki YAZILDI kümesine ekleyip diyagramı yeniden üretin.
"""

import math
import sys
from pathlib import Path

import pymupdf

PROJE = Path(__file__).resolve().parent.parent
CIKTI = PROJE / "docs" / "raporlar" / "gorseller" / "mimari_diyagrami.png"
FONT = r"C:\Windows\Fonts\arial.ttf"
FONT_KALIN = r"C:\Windows\Fonts\arialbd.ttf"

# Yazılmış modüller (bir modül yazılınca buraya ekleyin)
YAZILDI = {"document_loader.py", "text_cleaner.py", "chunker.py"}

# "hafta3" parametresiyle çalıştırılırsa, staj 3. haftasındaki durumu çizer:
# o zaman sadece document_loader.py yazılmıştı.
HAFTA3 = "hafta3" in sys.argv
if HAFTA3:
    YAZILDI = {"document_loader.py"}
    CIKTI = CIKTI.with_name("mimari_diyagrami_hafta3.png")

YESIL = (0.80, 0.93, 0.80)
GRI = (0.90, 0.90, 0.90)
KENAR = (0.25, 0.25, 0.25)
MAVI = (0.12, 0.23, 0.37)

GENISLIK, YUKSEKLIK = 168, 80  # kutu boyutu
BASLANGIC_X, ARALIK = 20, 198   # ilk kutunun x'i, kutular arası adım


def kutu(sayfa, x, y, baslik, alt=None, hazir=False):
    dikdortgen = pymupdf.Rect(x, y, x + GENISLIK, y + YUKSEKLIK)
    sayfa.draw_rect(dikdortgen, color=KENAR, fill=YESIL if hazir else GRI, width=1.5)
    sayfa.insert_textbox(
        pymupdf.Rect(x + 3, y + 8, x + GENISLIK - 3, y + 34), baslik,
        fontname="arialbd", fontsize=13, align=1,
    )
    if alt:
        sayfa.insert_textbox(
            pymupdf.Rect(x + 3, y + 38, x + GENISLIK - 3, y + YUKSEKLIK - 2), alt,
            fontname="arial", fontsize=12, align=1, color=(0.3, 0.3, 0.3),
        )
    return dikdortgen


def ok(sayfa, noktalar):
    """Noktalar arasında çizgi çizer, son noktaya ok başı koyar."""
    for a, b in zip(noktalar, noktalar[1:]):
        sayfa.draw_line(a, b, color=KENAR, width=1.8)
    (x1, y1), (x2, y2) = noktalar[-2], noktalar[-1]
    aci = math.atan2(y2 - y1, x2 - x1)
    boyut = 10
    sol = (x2 - boyut * math.cos(aci - 0.4), y2 - boyut * math.sin(aci - 0.4))
    sag = (x2 - boyut * math.cos(aci + 0.4), y2 - boyut * math.sin(aci + 0.4))
    sayfa.draw_polyline([sol, (x2, y2), sag], color=KENAR, fill=KENAR, closePath=True)


def main() -> None:
    belge = pymupdf.open()
    sayfa = belge.new_page(width=1000, height=385)
    sayfa.insert_font(fontname="arial", fontfile=FONT)
    sayfa.insert_font(fontname="arialbd", fontfile=FONT_KALIN)

    x = [BASLANGIC_X + i * ARALIK for i in range(5)]
    ortada = lambda y: y + YUKSEKLIK / 2
    yazildi = lambda dosya: dosya in YAZILDI

    # --- A) İndeksleme ---
    sayfa.insert_text((20, 32), "A) İNDEKSLEME  (bir kere yapılır)", fontname="arialbd", fontsize=17, color=MAVI)
    y1 = 48
    a1 = kutu(sayfa, x[0], y1, "Doküman", "PDF / Word / TXT", True)
    a2 = kutu(sayfa, x[1], y1, "Okuma ve temizleme", "document_loader.py" if HAFTA3 else "document_loader.py\ntext_cleaner.py", yazildi("document_loader.py"))
    a3 = kutu(sayfa, x[2], y1, "Parçalama", "chunker.py", yazildi("chunker.py"))
    a4 = kutu(sayfa, x[3], y1, "Vektöre çevirme", "embedder.py", yazildi("embedder.py"))
    a5 = kutu(sayfa, x[4], y1, "Vektör veritabanı", "ChromaDB", yazildi("chromadb"))
    for sol, sag in [(a1, a2), (a2, a3), (a3, a4), (a4, a5)]:
        ok(sayfa, [(sol.x1, ortada(y1)), (sag.x0, ortada(y1))])

    # --- B) Sorgu ---
    y2 = 235
    sayfa.insert_text((20, 213), "B) SORGU  (her soruda çalışır)", fontname="arialbd", fontsize=17, color=MAVI)
    b1 = kutu(sayfa, x[0], y2, "Kullanıcı sorusu", None, True)
    b2 = kutu(sayfa, x[1], y2, "İlgili parçaları bul", "retriever.py", yazildi("retriever.py"))
    b3 = kutu(sayfa, x[2], y2, "Cevap üret", "generator.py\n(prompt + LLM)", yazildi("generator.py"))
    b4 = kutu(sayfa, x[3], y2, "Cevap + kaynak", "dosya adı, sayfa,\nchunk no", yazildi("cevap"))
    b5 = kutu(sayfa, x[4], y2, "Arayüz", "ui.py (Streamlit)", yazildi("ui.py"))
    for sol, sag in [(b1, b2), (b2, b3), (b3, b4), (b4, b5)]:
        ok(sayfa, [(sol.x1, ortada(y2)), (sag.x0, ortada(y2))])

    # Vektör veritabanından retriever'a giden yol
    orta_y = y1 + YUKSEKLIK + (y2 - y1 - YUKSEKLIK) / 2
    ok(sayfa, [
        (a5.x0 + GENISLIK / 2, y1 + YUKSEKLIK),
        (a5.x0 + GENISLIK / 2, orta_y),
        (b2.x0 + GENISLIK / 2, orta_y),
        (b2.x0 + GENISLIK / 2, y2),
    ])

    # --- Açıklama ---
    sayfa.draw_rect(pymupdf.Rect(20, 345, 42, 363), color=KENAR, fill=YESIL)
    sayfa.insert_text((50, 360), "Yazıldı ve test edildi", fontname="arial", fontsize=13)
    sayfa.draw_rect(pymupdf.Rect(290, 345, 312, 363), color=KENAR, fill=GRI)
    sayfa.insert_text((320, 360), "Henüz yazılmadı", fontname="arial", fontsize=13)

    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    sayfa.get_pixmap(dpi=150).save(str(CIKTI))
    belge.close()
    print(f"Diyagram oluşturuldu: {CIKTI.relative_to(PROJE)}")


if __name__ == "__main__":
    main()
