"""chunker.py için testler.

Çalıştırma (proje klasöründen):
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from chunker import (
    _fixed_spans,
    chunk_documents,
    chunk_fixed,
    find_headings,
    is_heading,
    load_and_chunk,
    split_into_chunks,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def sayfa(metin, kaynak="x.txt", numara=1):
    """Test için sahte bir 'sayfa' üretir."""
    return {
        "content": metin,
        "metadata": {"source": kaynak, "file_path": kaynak, "page": numara, "file_type": "txt"},
    }


class FixedChunkTests(unittest.TestCase):
    def setUp(self):
        # Her kelime 10 karakter: kelime0000 kelime0001 ...
        self.text = " ".join(f"kelime{i:04d}" for i in range(200))
        self.words = set(self.text.split())

    def test_chunk_size_not_exceeded(self):
        for parca in chunk_fixed(self.text, 100, 20):
            self.assertLessEqual(len(parca), 100)

    def test_no_word_is_cut(self):
        for parca in chunk_fixed(self.text, 100, 20):
            for kelime in parca.split():
                self.assertIn(kelime, self.words)

    def test_overlap_exists(self):
        spans = _fixed_spans(self.text, 100, 20)
        for onceki, sonraki in zip(spans, spans[1:]):
            self.assertLess(sonraki[0], onceki[1])  # sonraki, öncekinin bittiği yerden önce başlıyor

    def test_zero_overlap_means_no_sharing(self):
        spans = _fixed_spans(self.text, 100, 0)
        for onceki, sonraki in zip(spans, spans[1:]):
            self.assertGreaterEqual(sonraki[0], onceki[1])

    def test_no_content_lost(self):
        bulunan = set()
        for parca in chunk_fixed(self.text, 100, 20):
            bulunan.update(parca.split())
        self.assertEqual(bulunan, self.words)

    def test_short_text_is_single_chunk(self):
        self.assertEqual(chunk_fixed("kısa metin", 500, 50), ["kısa metin"])

    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):
            chunk_fixed(self.text, 0, 0)
        with self.assertRaises(ValueError):
            chunk_fixed(self.text, 100, 100)
        with self.assertRaises(ValueError):
            chunk_fixed(self.text, 100, -1)


class HeadingTests(unittest.TestCase):
    def test_headings_detected(self):
        self.assertTrue(is_heading("1. ÇALIŞMA SAATLERİ VE İZİNLER"))
        self.assertTrue(is_heading("2.1. Alt başlık"))
        self.assertTrue(is_heading("Bölüm 2: Metin Parçalama"))

    def test_non_headings_rejected(self):
        self.assertFalse(is_heading("Bu bir cümledir."))
        self.assertFalse(is_heading("- 1 yıldan 5 yıla kadar"))
        self.assertFalse(is_heading("14 gün izin verilir."))
        self.assertFalse(is_heading(""))

    def test_find_headings_positions(self):
        metin = "Giriş\n1. BİRİNCİ\nmetin\n2. İKİNCİ"
        self.assertEqual(
            find_headings(metin),
            [(6, "1. BİRİNCİ"), (23, "2. İKİNCİ")],
        )


class ParagraphChunkTests(unittest.TestCase):
    def test_sections_and_ids(self):
        metin = "Giriş metni.\n\n1. BİRİNCİ\nBirinci metin.\n\n2. İKİNCİ\nİkinci metin."
        chunks = chunk_documents([sayfa(metin)], "paragraph", 500, 50)

        # Giriş, ilk bölümle birleşir -> toplam 2 chunk
        self.assertEqual(len(chunks), 2)
        self.assertEqual([c["metadata"]["section"] for c in chunks], ["1. BİRİNCİ", "2. İKİNCİ"])
        self.assertEqual([c["metadata"]["chunk_index"] for c in chunks], [1, 2])
        self.assertEqual([c["metadata"]["chunk_id"] for c in chunks], ["x.txt#1", "x.txt#2"])
        self.assertIn("Giriş metni.", chunks[0]["content"])

    def test_sections_never_mixed(self):
        metin = "1. A\nkısa\n\n2. B\nkısa"
        chunks = chunk_documents([sayfa(metin)], "paragraph", 500, 50)
        self.assertEqual(len(chunks), 2)  # sığsa bile farklı bölümler birleşmez

    def test_small_paragraphs_merged(self):
        chunks = split_into_chunks("a\n\nb\n\nc", "paragraph", 500, 50)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0][1], "a\n\nb\n\nc")

    def test_long_paragraph_is_split(self):
        uzun = " ".join(["sözcük"] * 200)  # yaklaşık 1400 karakter
        chunks = split_into_chunks(uzun, "paragraph", 500, 50)
        self.assertGreaterEqual(len(chunks), 3)
        for _, parca in chunks:
            self.assertLessEqual(len(parca), 500)

    def test_chunk_index_restarts_per_file(self):
        sayfalar = [sayfa("a", "bir.txt"), sayfa("b", "iki.txt")]
        chunks = chunk_documents(sayfalar)
        self.assertEqual([c["metadata"]["chunk_id"] for c in chunks], ["bir.txt#1", "iki.txt#1"])

    def test_chunk_index_continues_across_pages(self):
        sayfalar = [sayfa("birinci", "a.pdf", 1), sayfa("ikinci", "a.pdf", 2)]
        chunks = chunk_documents(sayfalar)
        self.assertEqual([c["metadata"]["chunk_index"] for c in chunks], [1, 2])
        self.assertEqual([c["metadata"]["page"] for c in chunks], [1, 2])

    def test_section_carries_across_pages_of_same_file(self):
        sayfalar = [
            sayfa("3. POLİTİKA\nBirinci sayfa metni.", "sgk.pdf", 3),
            sayfa("İkinci sayfa devam metni.", "sgk.pdf", 4),
            sayfa("Başlıksız başka dosya.", "diger.pdf", 1),
        ]
        chunks = chunk_documents(sayfalar)
        self.assertEqual(chunks[0]["metadata"]["section"], "3. POLİTİKA")
        self.assertEqual(chunks[1]["metadata"]["section"], "3. POLİTİKA")
        self.assertEqual(chunks[2]["metadata"]["section"], "")


class StrategyTests(unittest.TestCase):
    def test_unknown_strategy_rejected(self):
        with self.assertRaises(ValueError):
            split_into_chunks("metin", "olmayan", 500, 50)

    def test_fixed_strategy_assigns_sections(self):
        metin = "1. BİRİNCİ\n" + "alfa " * 30 + "\n\n2. İKİNCİ\n" + "beta " * 30
        chunks = chunk_documents([sayfa(metin)], "fixed", 100, 10)
        bolumler = [c["metadata"]["section"] for c in chunks]
        self.assertEqual(bolumler[0], "1. BİRİNCİ")
        self.assertIn("2. İKİNCİ", bolumler)


class RealDataTests(unittest.TestCase):
    """data/ klasöründeki gerçek örnek dokümanlarla uçtan uca test."""

    def setUp(self):
        self.chunks = load_and_chunk(str(DATA_DIR))

    def test_all_chunks_have_required_metadata(self):
        gerekli = {"source", "file_path", "page", "file_type", "chunk_index", "chunk_id", "section", "char_count"}
        self.assertGreater(len(self.chunks), 0)
        for c in self.chunks:
            self.assertTrue(gerekli <= set(c["metadata"]))
            self.assertTrue(c["content"].strip())
            self.assertEqual(c["metadata"]["char_count"], len(c["content"]))

    def test_chunk_ids_unique(self):
        idler = [c["metadata"]["chunk_id"] for c in self.chunks]
        self.assertEqual(len(idler), len(set(idler)))

    def test_metadata_values_are_chroma_compatible(self):
        # ChromaDB metadata değerleri yalnızca str/int/float/bool olabilir (None olamaz)
        for c in self.chunks:
            for deger in c["metadata"].values():
                self.assertIsInstance(deger, (str, int, float, bool))

    def test_sections_found_in_txt(self):
        bolumler = {c["metadata"]["section"] for c in self.chunks if c["metadata"]["source"] == "bilgi_edinme_hakki_kanunu_4982.txt"}
        self.assertIn("BİRİNCİ BÖLÜM", bolumler)
        self.assertIn("İKİNCİ BÖLÜM", bolumler)

    def test_pdf_pages_kept(self):
        sayfalar = {c["metadata"]["page"] for c in self.chunks if c["metadata"]["source"] == "deu_muhendislik_staj_yonergesi.pdf"}
        self.assertEqual(sayfalar, {1, 2, 3, 4, 5})

    def test_law_deadline_is_findable(self):
        # 4982 sayılı kanundaki "onbeş iş günü" cevap süresi parçaların birinde olmalı
        bulunan = [c for c in self.chunks if "onbeş iş günü" in c["content"].lower()]
        self.assertTrue(bulunan)
        self.assertEqual(bulunan[0]["metadata"]["source"], "bilgi_edinme_hakki_kanunu_4982.txt")


if __name__ == "__main__":
    unittest.main()
