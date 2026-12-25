"""
Test sorusu setini (tests/test_sorulari.json) doğrular.

Neden gerekli?
  Test setindeki "beklenen cevap" ve "anahtar ifade" bilgilerinin gerçekten
  dokümanda yazdığından emin olmalıyız. Yoksa testin sonucuna güvenemeyiz.

Kontroller:
  - Cevabı dokümanda olan sorular: anahtar ifade, belirtilen dosyada geçmeli
  - Cevabı dokümanda olmayan sorular: belirtilen anahtar sözcükler, belirtilen
    dosyalarda GEÇMEMELİ

Çalıştırma:  python scripts/test_seti_dogrula.py
"""

import json
import sys
from pathlib import Path

PROJE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJE / "src"))

from document_loader import load_directory
from text_cleaner import normalize_for_match


def main() -> int:
    sorular = json.loads((PROJE / "tests" / "test_sorulari.json").read_text(encoding="utf-8"))
    sayfalar = load_directory(str(PROJE / "data"), verbose=False)

    metin = {}
    for s in sayfalar:
        ad = s["metadata"]["source"]
        metin[ad] = metin.get(ad, "") + " " + normalize_for_match(s["content"])

    hatalar = 0
    for q in sorular:
        if q["dokumanda_var"]:
            anahtar = normalize_for_match(q["anahtar"])
            geciyor = [ad for ad, t in metin.items() if anahtar in t]
            durum = "OK " if q["kaynak"] in geciyor else "HATA"
            if durum == "HATA":
                hatalar += 1
            digerleri = [a for a in geciyor if a != q["kaynak"]]
            ek = f"  (ayrıca geçtiği yer: {digerleri})" if digerleri else ""
            print(f"[{durum}] S{q['id']:>2} anahtar={q['anahtar']!r:<48} kaynak={q['kaynak']}{ek}")
        else:
            sorun = []
            for dosya, sozcuk in q["yok_kontrol"]:
                if normalize_for_match(sozcuk) in metin[dosya]:
                    sorun.append((dosya, sozcuk))
            durum = "OK " if not sorun else "HATA"
            if sorun:
                hatalar += 1
            print(f"[{durum}] S{q['id']:>2} (dokümanda yok) kontrol edilen: {q['yok_kontrol']}  {('GEÇİYOR: ' + str(sorun)) if sorun else ''}")

    ust = sum(1 for q in sorular if q["dokumanda_var"])
    print(f"\nToplam {len(sorular)} soru ({ust} cevabı dokümanda var, {len(sorular) - ust} yok). Hata: {hatalar}")
    return 1 if hatalar else 0


if __name__ == "__main__":
    sys.exit(main())
