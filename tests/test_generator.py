"""prompt.py ve generator.py için birim testler (LLM çağrısı sahte fonksiyonla test edilir)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from generator import RAGGenerator, format_answer_output
from prompt import BULUNAMADI_MESAJI, build_user_prompt, format_sources


class FakeRetriever:
    def __init__(self, sonuclar):
        self._sonuclar = sonuclar

    def search(self, soru, top_k=5):
        return self._sonuclar[:top_k]


def _parca(sira, skor, metin, kaynak="kanun.txt", sayfa=1, chunk=1, bolum="BİRİNCİ BÖLÜM"):
    return {
        "rank": sira,
        "score": skor,
        "content": metin,
        "metadata": {"source": kaynak, "page": sayfa, "chunk_index": chunk, "section": bolum},
    }


class PromptTests(unittest.TestCase):
    def test_user_prompt_contains_numbered_sources_and_question(self):
        sonuclar = [_parca(1, 0.91, "Onbeş iş günü içinde cevap verilir.", "4982.txt", 1, 17, "ÜÇÜNCÜ BÖLÜM")]
        p = build_user_prompt("Süre kaç gündür?", sonuclar)
        self.assertIn("[1] Dosya: 4982.txt | Sayfa: 1 | Parça: 17 | Bölüm: ÜÇÜNCÜ BÖLÜM", p)
        self.assertIn("SORU: Süre kaç gündür?", p)

    def test_format_sources_includes_metadata_and_score(self):
        metin = format_sources([_parca(1, 0.912, "x", "staj.pdf", 3, 8, "ÜÇÜNCÜ BÖLÜM")])
        self.assertIn("staj.pdf", metin)
        self.assertIn("Sayfa 3", metin)
        self.assertIn("Chunk 8", metin)
        self.assertIn("0.912", metin)


class GeneratorTests(unittest.TestCase):
    def test_low_similarity_blocks_llm_call(self):
        cagrildi = False

        def fake_llm(sistem, kullanici):
            nonlocal cagrildi
            cagrildi = True
            return "Uydurma cevap"

        rag = RAGGenerator(
            retriever=FakeRetriever([_parca(1, 0.75, "Alakasız metin")]),
            llm_fn=fake_llm,
            min_skor=0.82,
        )
        sonuc = rag.answer("Türkiye'nin başkenti neresidir?")
        self.assertFalse(cagrildi)
        self.assertFalse(sonuc["bulundu"])
        self.assertEqual(sonuc["cevap"], BULUNAMADI_MESAJI)
        self.assertEqual(sonuc["kaynaklar"], [])
        self.assertEqual(sonuc["eleme_nedeni"], "benzerlik_esigi")

    def test_llm_refusal_hides_sources(self):
        rag = RAGGenerator(
            retriever=FakeRetriever([_parca(1, 0.90, "Staj süresi 6 haftadır.")]),
            llm_fn=lambda s, k: "Bu bilgi dokümanda bulunamadı.",
            min_skor=0.82,
        )
        sonuc = rag.answer("Stajda maaş ödenir mi?")
        self.assertFalse(sonuc["bulundu"])
        self.assertEqual(sonuc["cevap"], BULUNAMADI_MESAJI)
        self.assertEqual(sonuc["kaynaklar"], [])
        self.assertEqual(sonuc["eleme_nedeni"], "llm_reddetti")

    def test_cited_sources_are_filtered_to_used_ones(self):
        parcalar = [
            _parca(1, 0.92, "İlk parça", "a.pdf", 1, 1),
            _parca(2, 0.90, "Doğru bilgi burada", "b.pdf", 4, 12),
            _parca(3, 0.88, "Üçüncü parça", "c.txt", 1, 5),
        ]
        rag = RAGGenerator(
            retriever=FakeRetriever(parcalar),
            llm_fn=lambda s, k: "Doğru cevap b.pdf belgesinde yer alır [2].",
            min_skor=0.82,
        )
        sonuc = rag.answer("Soru?")
        self.assertTrue(sonuc["bulundu"])
        self.assertEqual(len(sonuc["kaynaklar"]), 1)
        self.assertEqual(sonuc["kaynaklar"][0]["metadata"]["source"], "b.pdf")
        cikti = format_answer_output(sonuc)
        self.assertIn("[2] b.pdf", cikti)  # cevaptaki [2] ile kaynak numarası tutmalı
        self.assertIn("Sayfa 4", cikti)

    def test_cited_valid_answer_with_belirtilmemistir_not_discarded(self):
        rag = RAGGenerator(
            retriever=FakeRetriever([_parca(1, 0.91, "Sigorta üniversitece ödenir.")]),
            llm_fn=lambda s, k: "Ücret belirtilmemiştir ancak sigorta üniversite tarafından ödenir [1].",
            min_skor=0.82,
        )
        sonuc = rag.answer("Sigorta ve ücret?")
        self.assertTrue(sonuc["bulundu"])
        self.assertIn("sigorta", sonuc["cevap"])

    def test_empty_question_rejected(self):
        rag = RAGGenerator(retriever=FakeRetriever([]), llm_fn=lambda s, k: "x")
        with self.assertRaises(ValueError):
            rag.answer("   ")

    def test_too_long_question_rejected(self):
        rag = RAGGenerator(retriever=FakeRetriever([]), llm_fn=lambda s, k: "x")
        with self.assertRaises(ValueError):
            rag.answer("a" * 1001)


if __name__ == "__main__":
    unittest.main()
