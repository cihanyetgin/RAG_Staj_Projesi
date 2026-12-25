"""
Ana çalıştırma dosyası (komut satırı arayüzü).

Kullanım:
    python src/main.py --index              Dokümanları okuyup ChromaDB'ye indeksler
    python src/main.py "Sorunuz burada"     Tek bir soruyu kaynak göstererek yanıtlar
    python src/main.py                      Etkileşimli soru-cevap modunu açar
"""

import sys

from generator import RAGGenerator, format_answer_output
from indexer import build_index


def main() -> None:
    if "--index" in sys.argv:
        build_index()
        return

    rag = RAGGenerator()

    if len(sys.argv) > 1:
        soru = " ".join(sys.argv[1:])
        print(format_answer_output(rag.answer(soru)))
        return

    print(f"RAG Soru-Cevap Sistemi hazır (LLM: {rag.model_adi}, Embedding: {rag.retriever.embedder.model_adi})")
    print("Çıkmak için 'q' yazın.\n")
    while True:
        soru = input("Soru: ").strip()
        if not soru or soru.lower() in {"q", "cikis", "çıkış", "exit"}:
            break
        print()
        print(format_answer_output(rag.answer(soru)))
        print("\n" + "-" * 60 + "\n")


if __name__ == "__main__":
    main()
