"""
11. gün: Embedding modellerini Türkçe örneklerle deneme ve karşılaştırma.

İki test yapar:
  A) Kısa örnek cümleler: Aynı anlama gelen cümleler birbirine yakın,
     alakasız cümleler uzak çıkıyor mu?
  B) Gerçek arama: Gerçek dokümanlardan üretilen chunk'lar içinde, test sorusunun
     cevabını içeren chunk ilk 1 / 3 / 5 sonuç arasında bulunuyor mu?

Çalıştırma:  python scripts/gun11_embedding_karsilastirma.py
(İlk çalıştırmada modeller internetten indirilir, birkaç GB yer kaplar.)
"""

import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import numpy as np

PROJE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJE / "src"))

from chunker import load_and_chunk
from text_cleaner import normalize_for_match

# Denenecek modeller: (kısa ad, Hugging Face adı, soru öneki, parça öneki)
MODELLER = [
    ("paraphrase-multilingual-MiniLM-L12-v2", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "", ""),
    ("multilingual-e5-small", "intfloat/multilingual-e5-small", "query: ", "passage: "),
    ("multilingual-e5-base", "intfloat/multilingual-e5-base", "query: ", "passage: "),
]

# A testi: benzer (aynı anlam) ve alakasız cümle çiftleri
BENZER_CIFTLER = [
    ("Staj yeri bulma sorumluluğu öğrenciye aittir.", "Öğrenci kendi staj yerini bulmakla yükümlüdür."),
    ("Bilgi edinme başvurusu onbeş iş günü içinde cevaplanır.", "Başvuruya en geç 15 iş günü içinde yanıt verilir."),
    ("Derslere devam zorunludur.", "Öğrencilerin derslere katılması gerekir."),
    ("Geç iade edilen kitaplara para cezası uygulanır.", "Kitabı zamanında teslim etmeyenden gecikme bedeli alınır."),
]
ALAKASIZ_CIFTLER = [
    ("Staj yeri bulma sorumluluğu öğrenciye aittir.", "Kütüphane hafta içi geç saatlere kadar açıktır."),
    ("Bilgi edinme başvurusu onbeş iş günü içinde cevaplanır.", "Şifreler Şifre Kullanım Politikasına göre belirlenir."),
    ("Derslere devam zorunludur.", "ISO 27001 standardı uygulanır."),
    ("Geç iade edilen kitaplara para cezası uygulanır.", "Staj defteri bir ay içinde düzeltilmelidir."),
]


def cosine(a, b):
    return float(np.dot(a, b))


def test_a(model, q_onek, p_onek):
    def vec(metin):
        return model.encode(p_onek + metin, normalize_embeddings=True)

    benzer = [cosine(vec(a), vec(b)) for a, b in BENZER_CIFTLER]
    alakasiz = [cosine(vec(a), vec(b)) for a, b in ALAKASIZ_CIFTLER]
    dogru_ayrim = sum(1 for s in benzer if s > max(alakasiz))
    return benzer, alakasiz, dogru_ayrim


def test_b(model, q_onek, p_onek, chunks, sorular):
    t0 = time.time()
    matris = model.encode([p_onek + c["content"] for c in chunks], normalize_embeddings=True, batch_size=16)
    indeks_suresi = time.time() - t0

    chunk_metinleri = [normalize_for_match(c["content"]) for c in chunks]
    kaynaklar = [c["metadata"]["source"] for c in chunks]
    sonuc = {"hit1": 0, "hit3": 0, "hit5": 0, "mrr": 0.0}
    kacirilan = []
    for q in sorular:
        vektor = model.encode(q_onek + q["soru"], normalize_embeddings=True)
        sirali = np.argsort(-(matris @ vektor))
        anahtar = normalize_for_match(q["anahtar"])
        sira = None
        for r, i in enumerate(sirali[:50], 1):
            if kaynaklar[i] == q["kaynak"] and anahtar in chunk_metinleri[i]:
                sira = r
                break
        if sira:
            sonuc["hit1"] += sira <= 1
            sonuc["hit3"] += sira <= 3
            sonuc["hit5"] += sira <= 5
            sonuc["mrr"] += 1 / sira
        if not sira or sira > 3:
            kacirilan.append((q["id"], sira))
    n = len(sorular)
    return {k: (v / n) for k, v in sonuc.items()}, indeks_suresi, kacirilan


def main():
    from sentence_transformers import SentenceTransformer

    sorular = [q for q in json.loads((PROJE / "tests" / "test_sorulari.json").read_text(encoding="utf-8")) if q["dokumanda_var"]]
    chunks = load_and_chunk(str(PROJE / "data"), strategy="paragraph", chunk_size=500, overlap=50)
    print(f"Chunk sayısı: {len(chunks)}   Soru sayısı: {len(sorular)}\n")

    ozet = []
    for kisa, hf_adi, q_onek, p_onek in MODELLER:
        print("=" * 70)
        print(f"MODEL: {kisa}  ({hf_adi})")
        t0 = time.time()
        model = SentenceTransformer(hf_adi)
        print(f"  Yükleme: {time.time() - t0:.1f} sn   boyut: {model.get_embedding_dimension()}   max_token: {model.max_seq_length}")

        benzer, alakasiz, dogru = test_a(model, q_onek, p_onek)
        print(f"  [A] Benzer çiftler    : {[round(s, 2) for s in benzer]}  ort={np.mean(benzer):.2f}")
        print(f"  [A] Alakasız çiftler  : {[round(s, 2) for s in alakasiz]}  ort={np.mean(alakasiz):.2f}")
        print(f"  [A] Ayrım: en düşük benzer skor, en yüksek alakasız skordan büyük mü? {dogru}/{len(benzer)} benzer çift")

        b, sure, kacan = test_b(model, q_onek, p_onek, chunks, sorular)
        print(f"  [B] Arama: hit@1={b['hit1']:.2f}  hit@3={b['hit3']:.2f}  hit@5={b['hit5']:.2f}  MRR={b['mrr']:.2f}   (indeksleme {sure:.1f} sn)")
        print(f"      İlk 3'te bulunamayan sorular (id, sıra): {kacan}")
        ozet.append((kisa, np.mean(benzer), np.mean(alakasiz), dogru, b, sure, model.max_seq_length))
        del model

    print("\n" + "=" * 70)
    print("ÖZET")
    print(f"{'Model':<40}{'Benzer':>8}{'Alakasız':>10}{'hit@1':>7}{'hit@3':>7}{'hit@5':>7}{'MRR':>6}{'Süre(sn)':>9}")
    for kisa, bz, al, dogru, b, sure, ms in ozet:
        print(f"{kisa:<40}{bz:>8.2f}{al:>10.2f}{b['hit1']:>7.2f}{b['hit3']:>7.2f}{b['hit5']:>7.2f}{b['mrr']:>6.2f}{sure:>9.1f}")


if __name__ == "__main__":
    main()
