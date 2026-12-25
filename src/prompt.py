"""
=============================================================================
MODÜL: prompt.py
AÇIKLAMA: LLM'e gönderilecek prompt şablonu ve kaynak gösterim biçimi.
          (Staj planı 16. ve 18. gün)

Temel kurallar:
  1. Model yalnızca getirilen kaynak parçalarına dayanarak cevap vermeli.
  2. Bilgi dokümanlarda yoksa uydurmamalı, sabit "bulunamadı" cümlesini dönmeli.
  3. Cevapta hangi kaynaktan yararlanıldığı [1], [2] şeklinde gösterilmeli.
=============================================================================
"""

from typing import Any, Dict, List

BULUNAMADI_MESAJI = "Bu bilgi dokümanda bulunamadı."

SISTEM_TALIMATI = (
    "Sen kurumsal ve akademik dokümanlara dayalı bir soru-cevap asistanısın.\n"
    "Kesin kurallar:\n"
    "1. Yalnızca aşağıda verilen KAYNAKLAR bölümündeki bilgileri kullan.\n"
    "2. Kendi genel bilgini kullanma, tahmin veya yorum ekleme.\n"
    "3. Sorunun cevabı verilen kaynaklarda açıkça yoksa başka hiçbir şey eklemeden "
    f"yalnızca şu cümleyi yaz: \"{BULUNAMADI_MESAJI}\"\n"
    "4. Cevabı kısa, net ve Türkçe yaz. Kullandığın her kaynağın numarasını "
    "ilgili cümlenin sonunda köşeli parantezle belirt (örnek: [1] veya [1, 2])."
)


def format_context(sonuclar: List[Dict[str, Any]]) -> str:
    """Getirilen chunk'ları LLM'in okuyabileceği numaralı kaynak metnine çevirir."""
    bloklar = []
    for i, s in enumerate(sonuclar, start=1):
        m = s["metadata"]
        bolum = f" | Bölüm: {m['section']}" if m.get("section") else ""
        baslik = f"[{i}] Dosya: {m['source']} | Sayfa: {m['page']} | Parça: {m['chunk_index']}{bolum}"
        bloklar.append(f"{baslik}\n{s['content']}")
    return "\n\n---\n\n".join(bloklar)


def build_user_prompt(soru: str, sonuclar: List[Dict[str, Any]]) -> str:
    """Kullanıcı sorusu ve getirilen kaynaklardan tam prompt oluşturur."""
    baglam = format_context(sonuclar)
    return (
        f"KAYNAKLAR:\n{baglam}\n\n"
        f"SORU: {soru}\n\n"
        "CEVAP:"
    )


def format_sources(sonuclar: List[Dict[str, Any]]) -> str:
    """Cevabın altında kullanıcıya gösterilecek okunaklı kaynak listesi.
    Cevap metnindeki [4] gibi atıfların kaynak listesiyle birebir tutması için
    her parçanın orijinal sırası (`rank`) korunur.
    """
    satirlar = []
    for i, s in enumerate(sonuclar, start=1):
        no = s.get("rank", i)
        m = s["metadata"]
        parcalar = [f"[{no}] {m['source']}", f"Sayfa {m['page']}", f"Chunk {m['chunk_index']}"]
        if m.get("section"):
            parcalar.append(f"Bölüm: {m['section']}")
        if "score" in s:
            parcalar.append(f"Skor: {s['score']:.3f}")
        satirlar.append(" | ".join(parcalar))
    return "\n".join(satirlar)
