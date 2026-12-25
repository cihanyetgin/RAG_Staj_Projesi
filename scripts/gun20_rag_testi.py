"""
20. gün: En az 20 soruyla (burada 36 soru: 30 dokümanda var + 6 dokümanda yok)
uçtan uca RAG testi.

Ölçülenler:
  - Cevaplanabilir sorularda cevap üretildi mi ve doğru kaynak (dosya adı) gösterildi mi?
  - Dokümanda olmayan sorularda "Bu bilgi dokümanda bulunamadı." diyerek
    halüsinasyonu engelledi mi? (Hangi katmanda elendi: benzerlik eşiği mi, LLM reddi mi?)

Çalıştırma:  python scripts/gun20_rag_testi.py
(API hız sınırına takılmamak için sorular arasında kısa bekleme yapar.)
"""

import json
import sys
import time
from pathlib import Path

PROJE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJE / "src"))

from generator import RAGGenerator


def main() -> None:
    sorular = json.loads((PROJE / "tests" / "test_sorulari.json").read_text(encoding="utf-8"))
    # İstenirse komut satırından soru sayısı sınırlandırılabilir (örn: python scripts/gun20_rag_testi.py 24)
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else len(sorular)
    if limit < len(sorular):
        yok_q_tum = [q for q in sorular if not q["dokumanda_var"]]
        yok_adet = min(len(yok_q_tum), 6 if limit >= 12 else max(1, limit // 3))
        var_q = [q for q in sorular if q["dokumanda_var"]][: max(0, limit - yok_adet)]
        sorular = var_q + yok_q_tum[:yok_adet]

    rag = RAGGenerator()
    print(f"LLM Modeli      : {rag.model_adi}")
    print(f"Embedding Modeli: {rag.retriever.embedder.model_adi}")
    print(f"Top-K / Eşik    : {rag.top_k} / {rag.min_skor}")
    print(f"Toplam Soru     : {len(sorular)}\n")

    kayitlar = []
    var_toplam = var_cevapli = var_kaynak_dogru = 0
    yok_toplam = yok_dogru_red = 0
    hata_sayisi = 0

    for idx, q in enumerate(sorular, 1):
        try:
            sonuc = rag.answer(q["soru"])
        except Exception as hata:
            hata_sayisi += 1
            print(f"[HATA] S{q['id']:>2}: {hata}")
            kayitlar.append({"id": q["id"], "soru": q["soru"], "hata": str(hata)})
            continue

        kaynak_dosyalar = [k["metadata"]["source"] for k in sonuc["kaynaklar"]]

        if q["dokumanda_var"]:
            var_toplam += 1
            cevap_verdi = sonuc["bulundu"]
            kaynak_dogru = q["kaynak"] in kaynak_dosyalar
            var_cevapli += cevap_verdi
            var_kaynak_dogru += kaynak_dogru
            etiket = "OK   " if (cevap_verdi and kaynak_dogru) else "EKSIK"
        else:
            yok_toplam += 1
            dogru_red = not sonuc["bulundu"]
            yok_dogru_red += dogru_red
            etiket = "RED  " if dogru_red else "HALUS"

        ozet_cevap = " ".join(sonuc["cevap"].split())[:105]
        print(f"[{etiket}] S{q['id']:>2} ({q['zorluk']:<5}) skor={sonuc['en_yuksek_skor']:.3f} | {ozet_cevap}")

        kayitlar.append(
            {
                "id": q["id"],
                "zorluk": q["zorluk"],
                "dokumanda_var": q["dokumanda_var"],
                "soru": q["soru"],
                "beklenen_cevap": q["beklenen_cevap"],
                "beklenen_kaynak": q["kaynak"],
                "uretilen_cevap": sonuc["cevap"],
                "bulundu": sonuc["bulundu"],
                "eleme_nedeni": sonuc["eleme_nedeni"],
                "en_yuksek_skor": sonuc["en_yuksek_skor"],
                "gosterilen_kaynaklar": [
                    {
                        "source": k["metadata"]["source"],
                        "page": k["metadata"]["page"],
                        "chunk_index": k["metadata"]["chunk_index"],
                        "section": k["metadata"].get("section", ""),
                        "score": k.get("score"),
                    }
                    for k in sonuc["kaynaklar"]
                ],
            }
        )

        # Ücretsiz API katmanında dakikadaki istek sınırına (RPM) takılmamak için kısa bekleme
        if sonuc["eleme_nedeni"] != "benzerlik_esigi" and not rag.model_adi.startswith("ollama/") and idx < len(sorular):
            time.sleep(1.2)

    print("\n" + "=" * 90)
    print("UÇTAN UCA RAG TEST ÖZETİ")
    if var_toplam:
        print(f"  Dokümanda var — cevap üretme  : {var_cevapli}/{var_toplam} (%{100 * var_cevapli / var_toplam:.1f})")
        print(f"  Dokümanda var — doğru kaynak  : {var_kaynak_dogru}/{var_toplam} (%{100 * var_kaynak_dogru / var_toplam:.1f})")
    if yok_toplam:
        print(f"  Dokümanda yok — doğru reddetme: {yok_dogru_red}/{yok_toplam} (%{100 * yok_dogru_red / yok_toplam:.1f})")
    print(f"  API/çalışma hatası            : {hata_sayisi}")
    print("=" * 90)

    cikti_json = PROJE / "docs" / "gun20_rag_sonuclari.json"
    cikti_json.write_text(json.dumps(kayitlar, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nAyrıntılı sonuçlar kaydedildi: {cikti_json.relative_to(PROJE)}")


if __name__ == "__main__":
    main()
