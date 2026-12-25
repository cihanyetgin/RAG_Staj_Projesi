"""indexer.py ve retriever.py için hızlı birim testler.

Gerçek embedding modelini (PyTorch) her testte yüklemek yerine deterministik
sahte bir embedder kullanılır; böylece ChromaDB indeksleme ve arama akışı
saniyeler içinde test edilir.

Çalıştırma:  python -m unittest discover -s tests -v
"""

import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from indexer import build_index, get_client
from retriever import Retriever


def _kapat(db_yolu: Path) -> None:
    """Windows'ta ChromaDB'nin açık SQLite dosyasını serbest bırakır."""
    try:
        get_client(db_yolu).clear_system_cache()
    except Exception:
        pass


class FakeEmbedder:
    """Basit kelime-torbası vektörü üreten sahte embedder (sadece test için)."""

    model_adi = "fake-test-embedder"
    KELIMELER = ["staj", "hafta", "izin", "kitap", "ceza", "bilgi", "kanun", "sınav", "devam", "şifre"]

    def _encode_one(self, metin: str):
        kucuk = metin.replace("İ", "i").replace("I", "ı").lower()
        vec = [float(kucuk.count(k)) for k in self.KELIMELER]
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def embed_passages(self, metinler, batch_size=16):
        return [self._encode_one(m) for m in metinler]

    def embed_query(self, soru):
        return self._encode_one(soru)


class IndexerAndRetrieverTests(unittest.TestCase):
    def test_build_index_and_search_returns_relevant_chunk(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as gecici:
            veri = Path(gecici) / "data"
            db = Path(gecici) / "chroma"
            veri.mkdir()
            (veri / "staj.txt").write_text(
                "1. STAJ\nZorunlu staj süresi 6 hafta olup staj komisyonu onaylar.",
                encoding="utf-8",
            )
            (veri / "kutuphane.txt").write_text(
                "1. CEZA\nGeç iade edilen kitap için günlük 5 TL ceza uygulanır.",
                encoding="utf-8",
            )
            (veri / "sinav.txt").write_text(
                "1. SINAV\nDerslere devam etmeyen öğrenci sınav hakkını kaybeder.",
                encoding="utf-8",
            )

            embedder = FakeEmbedder()
            adet = build_index(data_klasoru=veri, chroma_klasoru=db, embedder=embedder, verbose=False)
            self.assertEqual(adet, 3)
            # reset=False ile tekrar çalıştırmak DuplicateIDError vermemeli (upsert)
            adet2 = build_index(data_klasoru=veri, chroma_klasoru=db, embedder=embedder, reset=False, verbose=False)
            self.assertEqual(adet2, 3)

            retriever = Retriever(chroma_klasoru=db, embedder=embedder)
            sonuclar = retriever.search("Geç iade edilen kitap cezası nedir?", top_k=3)
            _kapat(db)

            self.assertEqual(len(sonuclar), 3)
            self.assertEqual(sonuclar[0]["metadata"]["source"], "kutuphane.txt")
            self.assertEqual(sonuclar[0]["rank"], 1)
            self.assertGreater(sonuclar[0]["score"], sonuclar[1]["score"])
            self.assertEqual(sonuclar[0]["metadata"]["embedding_modeli"], "fake-test-embedder")

    def test_empty_query_raises_value_error(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as gecici:
            veri = Path(gecici) / "data"
            db = Path(gecici) / "chroma"
            veri.mkdir()
            (veri / "a.txt").write_text("Bilgi edinme kanunu metni.", encoding="utf-8")

            embedder = FakeEmbedder()
            build_index(data_klasoru=veri, chroma_klasoru=db, embedder=embedder, verbose=False)
            retriever = Retriever(chroma_klasoru=db, embedder=embedder)

            with self.assertRaises(ValueError):
                retriever.search("   ")
            # top_k (5) koleksiyondaki chunk sayısından (1) büyük olsa bile hata vermemeli
            tek = retriever.search("bilgi kanunu", top_k=5)
            self.assertEqual(len(tek), 1)
            _kapat(db)

    def test_missing_collection_gives_clear_error(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as gecici:
            db = Path(gecici) / "bos_db"
            with self.assertRaises(RuntimeError):
                Retriever(chroma_klasoru=db, embedder=FakeEmbedder())
            _kapat(db)


if __name__ == "__main__":
    unittest.main()
