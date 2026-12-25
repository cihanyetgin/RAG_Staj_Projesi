"""text_cleaner.py ve document_loader.py için testler.

Çalıştırma (proje klasöründen):
    python -m unittest discover -s tests -v
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import pymupdf

from document_loader import load_document, load_txt
from text_cleaner import clean_text, remove_page_numbers, remove_repeated_lines


class CleanTextTests(unittest.TestCase):
    def test_collapses_spaces_and_blank_lines(self):
        ham = "  Merhaba    dünya \n\n\n\n  nasılsın?  "
        self.assertEqual(clean_text(ham), "Merhaba dünya\n\nnasılsın?")

    def test_removes_invisible_characters(self):
        self.assertEqual(clean_text("bil\u00adgi"), "bilgi")  # soft hyphen
        self.assertEqual(clean_text("a\u200bb"), "ab")        # sıfır genişlikli boşluk
        self.assertEqual(clean_text("a\xa0b"), "a b")         # bölünmez boşluk

    def test_empty_input(self):
        self.assertEqual(clean_text(""), "")
        self.assertEqual(clean_text(None), "")

    def test_turkish_characters_preserved(self):
        metin = "Çalışan öğrenci ığüşöç İĞÜŞÖÇ"
        self.assertEqual(clean_text(metin), metin)


class PageNumberTests(unittest.TestCase):
    def test_removes_page_number_lines(self):
        ham = "Metin\n3\nSayfa 4\n- 5 -\n2 / 10\nDevam"
        self.assertEqual(remove_page_numbers(ham), "Metin\nDevam")

    def test_keeps_numbers_inside_sentences(self):
        self.assertEqual(remove_page_numbers("Yıllık izin 14 gündür"), "Yıllık izin 14 gündür")

    def test_keeps_long_numbers_like_years(self):
        self.assertEqual(remove_page_numbers("2023"), "2023")


class RepeatedLinesTests(unittest.TestCase):
    def test_removes_header_and_footer(self):
        pages = [
            f"Rapor Başlığı\n{govde}\nSayfa {i}"
            for i, govde in enumerate(["Birinci metin", "İkinci metin", "Üçüncü metin", "Dördüncü metin"], 1)
        ]
        sonuc = remove_repeated_lines(pages)
        self.assertEqual(sonuc, ["Birinci metin", "İkinci metin", "Üçüncü metin", "Dördüncü metin"])

    def test_too_few_pages_unchanged(self):
        pages = ["Başlık\nA\nSayfa 1", "Başlık\nB\nSayfa 2"]
        self.assertEqual(remove_repeated_lines(pages), pages)

    def test_body_text_in_middle_is_kept(self):
        ortak = "Tekrar eden cümle"
        govde = [f"Başlık\nSatır a{i}\nSatır b{i}\nSatır c{i}\n{ortak}\nSatır d{i}\nSatır e{i}\nSatır f{i}\nAltlık" for i in range(4)]
        sonuc = remove_repeated_lines(govde)
        for sayfa in sonuc:
            self.assertIn(ortak, sayfa)       # ortadaki metne dokunulmadı
            self.assertNotIn("Başlık", sayfa)  # kenardaki başlık silindi
            self.assertNotIn("Altlık", sayfa)


class LoaderTests(unittest.TestCase):
    def test_pdf_header_footer_removed_and_pages_kept(self):
        with tempfile.TemporaryDirectory() as klasor:
            yol = Path(klasor) / "deneme.pdf"
            pdf = pymupdf.open()
            for i, govde in enumerate(["Alpha bolumu metni", "Beta bolumu metni", "Gamma bolumu metni", "Delta bolumu metni"], 1):
                sayfa = pdf.new_page()
                sayfa.insert_text((50, 30), "Kurum Rapor Basligi")
                sayfa.insert_text((50, 100), govde)
                sayfa.insert_text((50, 800), f"Sayfa {i}")
            pdf.save(yol)
            pdf.close()

            sonuc = load_document(str(yol))

        self.assertEqual([d["metadata"]["page"] for d in sonuc], [1, 2, 3, 4])
        for d in sonuc:
            self.assertNotIn("Kurum Rapor", d["content"])
            self.assertNotIn("Sayfa", d["content"])
        self.assertEqual(sonuc[0]["content"], "Alpha bolumu metni")

    def test_docx_tables_are_read_in_order(self):
        import docx

        with tempfile.TemporaryDirectory() as klasor:
            yol = Path(klasor) / "tablolu.docx"
            belge = docx.Document()
            belge.add_paragraph("Önce paragraf")
            tablo = belge.add_table(rows=2, cols=2)
            tablo.cell(0, 0).text = "Kullanıcı"
            tablo.cell(0, 1).text = "Süre"
            tablo.cell(1, 0).text = "Lisans"
            tablo.cell(1, 1).text = "15 gün"
            belge.add_paragraph("Sonra paragraf")
            belge.save(yol)

            icerik = load_document(str(yol))[0]["content"]

        self.assertIn("Lisans | 15 gün", icerik)
        self.assertLess(icerik.index("Önce paragraf"), icerik.index("Lisans | 15 gün"))
        self.assertLess(icerik.index("Lisans | 15 gün"), icerik.index("Sonra paragraf"))

    def test_txt_cp1254_fallback(self):
        with tempfile.TemporaryDirectory() as klasor:
            yol = Path(klasor) / "eski.txt"
            yol.write_bytes("Şirket çalışanı öğrenci".encode("cp1254"))
            sonuc = load_txt(str(yol))
        self.assertEqual(sonuc[0]["content"], "Şirket çalışanı öğrenci")

    def test_unsupported_extension_returns_empty(self):
        self.assertEqual(load_document("rapor.xyz"), [])

    def test_metadata_keys(self):
        veri = Path(__file__).resolve().parent.parent / "data" / "bilgi_edinme_hakki_kanunu_4982.txt"
        d = load_document(str(veri))[0]
        self.assertEqual(
            set(d["metadata"]), {"source", "file_path", "page", "file_type"}
        )
        self.assertEqual(d["metadata"]["source"], "bilgi_edinme_hakki_kanunu_4982.txt")


if __name__ == "__main__":
    unittest.main()
