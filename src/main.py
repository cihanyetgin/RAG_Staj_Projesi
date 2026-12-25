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

    try:
        rag = RAGGenerator()
    except RuntimeError as hata:
        print(f"[HATA] {hata}")
        sys.exit(1)

    if len(sys.argv) > 1:
        soru = " ".join(sys.argv[1:]).strip()
        try:
            print(format_answer_output(rag.answer(soru)))
        except (ValueError, RuntimeError) as hata:
            print(f"[HATA] {hata}")
            sys.exit(1)
        return

    print(f"RAG Soru-Cevap Sistemi hazır (LLM: {rag.model_adi}, Embedding: {rag.retriever.embedder.model_adi})")
    print("Çıkmak için 'q' yazın.\n")
    while True:
        try:
            soru = input("Soru: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nÇıkılıyor...")
            break
        if not soru or soru.lower() in {"q", "cikis", "çıkış", "exit"}:
            break
        print()
        try:
            print(format_answer_output(rag.answer(soru)))
        except (ValueError, RuntimeError) as hata:
            print(f"[HATA] {hata}")
        print("\n" + "-" * 60 + "\n")


if __name__ == "__main__":
    main()
