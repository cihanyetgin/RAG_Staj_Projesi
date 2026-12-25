"""
15. gün: Retrieval (arama) başarısının test edilmesi ve yanlış/eksik sonuçların analizi.

tests/test_sorulari.json içindeki 30 cevaplanabilir soru + 6 dokümanda olmayan
soruyu ChromaDB indeksi üzerinde sorgular:
  - Hit@1, Hit@3, Hit@5 ve MRR oranlarını hesaplar
  - İlk 3'te bulunamayan soruları ve getirdiği yanlış parçaları ayrıntılı gösterir
  - Dokümanda olmayan soruların en yüksek benzerlik skorlarını ölçer (eşik seçimi için)

Çalıştırma:  python scripts/gun15_retrieval_testi.py
"""

import json
import sys
from pathlib import Path

PROJE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJE / "src"))

import config
from retriever import Retriever
from text_cleaner import normalize_for_match


def main() -> None:
    sorular = json.loads((PROJE / "tests" / "test_sorulari.json").read_text(encoding="utf-8"))
    retriever = Retriever()

    var_sorular = [q for q in sorular if q["dokumanda_var"]]
    yok_sorular = [q for q in sorular if not q["dokumanda_var"]]

    hit1 = hit3 = hit5 = 0
    mrr = 0.0
    var_en_yuksek_skorlar = []
    kacirilanlar = []

    print(f"Model: {retriever.embedder.model_adi}   Toplam chunk: {retriever.koleksiyon.count()}\n")
    print(f"{'ID':>3} {'Zorluk':<6} {'Sıra':>5} {'Top1 Skor':>9} {'Kaynak Doğru?':<14} Soru")
    print("-" * 95)

    for q in var_sorular:
        sonuclar = retriever.search(q["soru"], top_k=5)
        var_en_yuksek_skorlar.append(sonuclar[0]["score"])
        anahtar = normalize_for_match(q["anahtar"])

        bulunan_sira = None
        for s in sonuclar:
            if s["metadata"]["source"] == q["kaynak"] and anahtar in normalize_for_match(s["content"]):
                bulunan_sira = s["rank"]
                break

        if bulunan_sira is not None:
            hit1 += bulunan_sira <= 1
            hit3 += bulunan_sira <= 3
            hit5 += bulunan_sira <= 5
            mrr += 1.0 / bulunan_sira

        kaynak_top1 = "EVET" if sonuclar[0]["metadata"]["source"] == q["kaynak"] else "HAYIR"
        sira_str = str(bulunan_sira) if bulunan_sira else "-"
        print(f"S{q['id']:>2} {q['zorluk']:<6} {sira_str:>5} {sonuclar[0]['score']:>9.3f} {kaynak_top1:<14} {q['soru'][:55]}")

        if bulunan_sira is None or bulunan_sira > 3:
            kacirilanlar.append((q, bulunan_sira, sonuclar[:3]))

    n = len(var_sorular)
    print("\n" + "=" * 95)
    print("RETRIEVAL BAŞARI ÖZETİ (30 cevaplanabilir soru)")
    print(f"  Hit@1 : {hit1}/{n}  (%{100 * hit1 / n:.1f})")
    print(f"  Hit@3 : {hit3}/{n}  (%{100 * hit3 / n:.1f})")
    print(f"  Hit@5 : {hit5}/{n}  (%{100 * hit5 / n:.1f})")
    print(f"  MRR   : {mrr / n:.3f}")
    print(f"  Top-1 skor aralığı (dokümanda var): min={min(var_en_yuksek_skorlar):.3f}, ort={sum(var_en_yuksek_skorlar)/n:.3f}, max={max(var_en_yuksek_skorlar):.3f}")

    # Dokümanda olmayan soruların benzerlik skorları
    print("\n" + "=" * 95)
    print("DOKÜMANDA OLMAYAN SORULARIN EN YÜKSEK BENZERLİK SKORLARI (6 soru)")
    yok_skorlar = []
    for q in yok_sorular:
        sonuc = retriever.search(q["soru"], top_k=1)[0]
        yok_skorlar.append(sonuc["score"])
        print(f"  S{q['id']:>2}  top1_skor={sonuc['score']:.3f}  getirilen={sonuc['metadata']['source']:<36}  {q['soru']}")
    print(f"  Top-1 skor aralığı (dokümanda yok): min={min(yok_skorlar):.3f}, ort={sum(yok_skorlar)/len(yok_skorlar):.3f}, max={max(yok_skorlar):.3f}")

    # İlk 3'te kaçırılan soruların analizi
    if kacirilanlar:
        print("\n" + "=" * 95)
        print(f"İLK 3'TE BULUNAMAYAN SORULARIN ANALİZİ ({len(kacirilanlar)} soru)")
        for q, sira, top3 in kacirilanlar:
            print(f"\n  S{q['id']} (bulunan sıra={sira}): {q['soru']}")
            print(f"    Beklenen kaynak : {q['kaynak']}  |  anahtar: {q['anahtar']!r}")
            for s in top3:
                ozet = " ".join(s["content"].split())[:110]
                print(f"    [{s['rank']}] skor={s['score']:.3f} {s['metadata']['source']} (s.{s['metadata']['page']}, c.{s['metadata']['chunk_index']}): {ozet}...")


if __name__ == "__main__":
    main()
