"""
=============================================================================
MODÜL: retriever.py
AÇIKLAMA: Kullanıcının sorusuna en çok benzeyen doküman parçalarını getirir.
          (Staj planı 14. gün)

Nasıl çalışıyor?
  1. Soru, dokümanları indekslerken kullanılan modelle vektöre çevrilir.
  2. ChromaDB'de bu vektöre en yakın `top_k` chunk bulunur.
  3. Her sonuç, benzerlik skoru ve kaynak bilgisiyle (dosya, sayfa, bölüm) döner.

Skor: 0 ile 1 arası "kosinüs benzerliği". 1'e ne kadar yakınsa soru ile parça
o kadar benzerdir.

Komut satırından deneme:   python src/retriever.py "Staj yeri bulma sorumluluğu kime aittir?"
=============================================================================
"""

import sys
from pathlib import Path
from typing import Any, Dict, List

import config
from indexer import get_client


class Retriever:
    def __init__(self, chroma_klasoru: Path = config.CHROMA_KLASORU, embedder=None):
        if embedder is None:
            from embedder import Embedder

            embedder = Embedder()
        self.embedder = embedder

        client = get_client(chroma_klasoru)
        try:
            self.koleksiyon = client.get_collection(config.KOLEKSIYON_ADI)
        except Exception as hata:
            raise RuntimeError(
                "Vektör veritabanı bulunamadı. Önce indeksleme yapın:  python src/indexer.py"
            ) from hata

    def search(self, soru: str, top_k: int = config.TOP_K) -> List[Dict[str, Any]]:
        """Soruya en yakın top_k chunk'ı skorlarıyla döndürür (en benzer ilk sırada)."""
        if not soru or not soru.strip():
            raise ValueError("Soru boş olamaz")

        toplam = self.koleksiyon.count()
        if toplam == 0:
            return []

        sonuc = self.koleksiyon.query(
            query_embeddings=[self.embedder.embed_query(soru)],
            n_results=min(top_k, toplam),
            include=["documents", "metadatas", "distances"],
        )
        cikti = []
        for sira, (metin, meta, uzaklik) in enumerate(
            zip(sonuc["documents"][0], sonuc["metadatas"][0], sonuc["distances"][0]), start=1
        ):
            cikti.append(
                {
                    "rank": sira,
                    "score": round(1 - uzaklik, 4),  # ChromaDB uzaklık verir; benzerlik = 1 - uzaklık
                    "content": metin,
                    "metadata": meta,
                }
            )
        return cikti


def sonuclari_yazdir(soru: str, sonuclar: List[Dict[str, Any]]) -> None:
    print(f"\nSORU: {soru}\n")
    for s in sonuclar:
        m = s["metadata"]
        bolum = m.get("section") or "-"
        print(f"[{s['rank']}] skor={s['score']:.3f} | {m['source']} | sayfa {m['page']} | chunk {m['chunk_index']} | bölüm: {bolum}")
        print("    " + " ".join(s["content"].split())[:240] + ("..." if len(s["content"]) > 240 else ""))
        print()


if __name__ == "__main__":
    soru = " ".join(sys.argv[1:]) or "Staj yeri bulma sorumluluğu kime aittir?"
    sonuclari_yazdir(soru, Retriever().search(soru))
