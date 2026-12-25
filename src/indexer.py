"""
=============================================================================
MODÜL: indexer.py
AÇIKLAMA: İndeksleme akışı: dokümanları yükle -> temizle -> chunk'la ->
          embedding üret -> ChromaDB'ye kaydet. (Staj planı 12-13. gün)

Tek komutla çalıştırma:   python src/indexer.py
=============================================================================
"""

import time
from pathlib import Path
from typing import Optional

import chromadb
from chromadb.config import Settings

import config
from chunker import load_and_chunk


def get_client(chroma_klasoru: Path):
    """Diske kayıt yapan ChromaDB istemcisi."""
    return chromadb.PersistentClient(path=str(chroma_klasoru), settings=Settings(anonymized_telemetry=False))


def build_index(
    data_klasoru: Path = config.DATA_KLASORU,
    chroma_klasoru: Path = config.CHROMA_KLASORU,
    embedder=None,
    reset: bool = True,
    verbose: bool = True,
) -> int:
    """
    data_klasoru içindeki tüm dokümanları indeksler. Eklenen chunk sayısını döndürür.

    reset=True ise eski indeks silinip baştan oluşturulur (aynı chunk'ların iki kez
    eklenmesini önler).
    """
    if embedder is None:
        from embedder import Embedder

        embedder = Embedder()

    def yaz(mesaj):
        if verbose:
            print(mesaj)

    t0 = time.time()
    yaz(f"1/4 Dokümanlar okunuyor ve parçalanıyor: {data_klasoru}")
    chunks = load_and_chunk(
        str(data_klasoru),
        strategy=config.CHUNK_STRATEJISI,
        chunk_size=config.CHUNK_BOYUTU,
        overlap=config.CHUNK_OVERLAP,
    )
    if not chunks:
        raise RuntimeError(f"Hiç doküman/chunk bulunamadı: {data_klasoru}")
    dosya_sayisi = len({c["metadata"]["source"] for c in chunks})
    yaz(f"    {dosya_sayisi} dokümandan {len(chunks)} chunk üretildi.")

    yaz(f"2/4 Embedding üretiliyor (model: {embedder.model_adi})...")
    vektorler = embedder.embed_passages([c["content"] for c in chunks])
    yaz(f"    {len(vektorler)} vektör üretildi, boyut: {len(vektorler[0])}")

    yaz("3/4 Vektör veritabanı hazırlanıyor...")
    client = get_client(chroma_klasoru)
    if reset:
        try:
            client.delete_collection(config.KOLEKSIYON_ADI)
        except Exception:
            pass  # koleksiyon zaten yoksa sorun değil
    koleksiyon = client.get_or_create_collection(config.KOLEKSIYON_ADI, metadata={"hnsw:space": "cosine"})

    yaz("4/4 Chunk'lar ChromaDB'ye kaydediliyor...")
    toplu = 64
    for i in range(0, len(chunks), toplu):
        parca = chunks[i : i + toplu]
        koleksiyon.add(
            ids=[c["metadata"]["chunk_id"] for c in parca],
            documents=[c["content"] for c in parca],
            embeddings=vektorler[i : i + toplu],
            metadatas=[{**c["metadata"], "embedding_modeli": embedder.model_adi} for c in parca],
        )

    yaz(f"Bitti. Toplam {koleksiyon.count()} chunk kaydedildi ({time.time() - t0:.1f} sn).")
    return koleksiyon.count()


if __name__ == "__main__":
    build_index()
