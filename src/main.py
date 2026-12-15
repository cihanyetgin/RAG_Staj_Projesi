"""
Ana çalıştırma dosyası.

Şu an yaptığı iş: data/ klasöründeki dokümanları okur, chunk'lara böler ve
özet gösterir. İleride buraya embedding, arama ve cevap üretme adımları eklenecek.

Çalıştırma:  python src/main.py

(Bu dosyanın ilk hâli, "annual leave" kelimesini arayan basit bir
prototipti. Git geçmişinde duruyor.)
"""

from collections import Counter
from pathlib import Path

from chunker import load_and_chunk

DATA_FOLDER = Path(__file__).resolve().parent.parent / "data"


def main() -> None:
    chunks = load_and_chunk(str(DATA_FOLDER), strategy="paragraph", chunk_size=500, overlap=50)

    per_file = Counter(chunk["metadata"]["source"] for chunk in chunks)
    print(f"Toplam {len(chunks)} chunk üretildi:\n")
    for name, count in per_file.items():
        print(f"  {name}: {count} chunk")

    print("\nÖrnek chunk:")
    sample = chunks[0]
    print(f"  Kaynak : {sample['metadata']['source']} (sayfa {sample['metadata']['page']})")
    print(f"  Bölüm  : {sample['metadata']['section'] or '-'}")
    print(f"  Metin  : {sample['content'][:120]!r}")


if __name__ == "__main__":
    main()
