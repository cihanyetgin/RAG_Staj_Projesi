"""
Chunk boyutu deneyi (staj planı 8. gün).

data/ klasöründeki dokümanları farklı strateji ve boyutlarla parçalar,
sonuçları karşılaştırır.

Çalıştırma:  python scripts/chunk_denemesi.py
"""

import sys
from pathlib import Path

PROJE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJE / "src"))

from chunker import chunk_documents
from document_loader import load_directory

AYARLAR = [
    # (strateji, chunk_size, overlap)
    ("fixed", 200, 20),
    ("fixed", 500, 50),
    ("fixed", 1000, 100),
    ("paragraph", 200, 20),
    ("paragraph", 500, 50),
    ("paragraph", 1000, 100),
]


def ozet(chunks):
    uzunluklar = [len(c["content"]) for c in chunks]
    return len(chunks), sum(uzunluklar) // len(uzunluklar), min(uzunluklar), max(uzunluklar)


def main():
    sayfalar = load_directory(str(PROJE / "data"), verbose=False)
    toplam_karakter = sum(len(s["content"]) for s in sayfalar)
    print(f"Doküman sayfası: {len(sayfalar)}   Toplam karakter: {toplam_karakter}\n")

    print(f"{'Strateji':<10} {'Boyut':>6} {'Overlap':>8} | {'Chunk':>6} {'Ortalama':>9} {'En kısa':>8} {'En uzun':>8}")
    print("-" * 66)
    for strateji, boyut, overlap in AYARLAR:
        chunks = chunk_documents(sayfalar, strateji, boyut, overlap)
        adet, ortalama, en_kisa, en_uzun = ozet(chunks)
        print(f"{strateji:<10} {boyut:>6} {overlap:>8} | {adet:>6} {ortalama:>9} {en_kisa:>8} {en_uzun:>8}")

    # Aynı dosyada iki stratejinin farkını göster
    print("\n" + "=" * 66)
    print("ÖRNEK: bilgi_edinme_hakki_kanunu_4982.txt  (boyut=300, overlap=30)")
    print("=" * 66)
    secilen = [s for s in sayfalar if s["metadata"]["source"] == "bilgi_edinme_hakki_kanunu_4982.txt"]
    for strateji in ("fixed", "paragraph"):
        chunks = chunk_documents(secilen, strateji, 300, 30)
        print(f"\n--- {strateji}: {len(chunks)} chunk ---")
        for c in chunks[:4]:
            m = c["metadata"]
            ilk = c["content"].replace("\n", " ")[:70]
            print(f"  #{m['chunk_index']:<2} ({m['char_count']:>3} kr) bölüm={m['section'][:28]!r:<31} \"{ilk}...\"")


if __name__ == "__main__":
    main()
