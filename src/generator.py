"""
=============================================================================
MODÜL: generator.py
AÇIKLAMA: Getirilen doküman parçalarını kullanarak LLM yardımıyla kaynak
          gösterimli cevap üretir ve halüsinasyonu (uydurma cevabı) önler.
          (Staj planı 17-19. gün)

İki katmanlı halüsinasyon koruması:
  1) Benzerlik eşiği: Getirilen en yüksek skor eşik değerinin altındaysa
     LLM hiç çağrılmaz, doğrudan "Bu bilgi dokümanda bulunamadı." döner.
  2) Sıkı prompt + cevap kontrolü: Konuyla benzer kelimeler içerse bile
     cevabı metinde yoksa LLM "bulunamadı" der ve sahte kaynak gösterilmez.

Desteklenen LLM sağlayıcıları (.env dosyasından otomatik algılanır):
  - GEMINI_API_KEY  -> Google Gemini API (ücretsiz katman: aistudio.google.com)
  - GROQ_API_KEY    -> Groq API (ücretsiz katman: console.groq.com)
  - OPENAI_API_KEY  -> OpenAI veya OpenAI uyumlu API
  - OLLAMA_MODEL    -> Yerel Ollama sunucusu (API anahtarı gerekmez)

Komut satırından deneme:
    python src/generator.py "Bilgi edinme başvurusuna kaç iş günü içinde cevap verilir?"
=============================================================================
"""

import os
import re
import sys
import time
from typing import Any, Callable, Dict, List, Optional

import requests
from dotenv import load_dotenv

import config
from prompt import BULUNAMADI_MESAJI, SISTEM_TALIMATI, build_user_prompt, format_sources
from retriever import Retriever

load_dotenv(config.PROJE_KLASORU / ".env")

_ATIF_KALIBI = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")


def _call_gemini(sistem: str, kullanici: str, api_key: str, model: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    basliklar = {"x-goog-api-key": api_key, "Content-Type": "application/json"}
    govde = {
        "system_instruction": {"parts": [{"text": sistem}]},
        "contents": [{"role": "user", "parts": [{"text": kullanici}]}],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": 2048,
        },
    }
    for deneme in range(3):
        yanit = requests.post(url, headers=basliklar, json=govde, timeout=60)
        if yanit.status_code == 429 and deneme < 2:
            time.sleep(15 * (deneme + 1))  # ücretsiz API hız sınırına takılırsa bekle
            continue
        break
    if yanit.status_code != 200:
        raise RuntimeError(f"Gemini API hatası ({yanit.status_code}): {yanit.text[:300]}")
    veri = yanit.json()
    try:
        adaylar = veri.get("candidates") or []
        if not adaylar or "content" not in adaylar[0]:
            neden = adaylar[0].get("finishReason", "bilinmiyor") if adaylar else "boş yanıt"
            raise RuntimeError(f"Gemini yanıt üretemedi (neden: {neden})")
        parcalar = adaylar[0]["content"].get("parts", [])
        metinler = [p["text"] for p in parcalar if "text" in p and not p.get("thought")]
        cevap = "".join(metinler).strip()
        if not cevap:
            raise RuntimeError("Gemini boş metin döndürdü.")
        return cevap
    except RuntimeError:
        raise
    except (KeyError, IndexError, TypeError) as hata:
        raise RuntimeError(f"Beklenmeyen Gemini yanıtı: {veri}") from hata


def _call_openai_compatible(sistem: str, kullanici: str, api_key: str, base_url: str, model: str) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    basliklar = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    govde = {
        "model": model,
        "temperature": 0.1,
        "max_tokens": 1024,
        "messages": [
            {"role": "system", "content": sistem},
            {"role": "user", "content": kullanici},
        ],
    }
    yanit = requests.post(url, headers=basliklar, json=govde, timeout=60)
    if yanit.status_code != 200:
        raise RuntimeError(f"LLM API hatası ({yanit.status_code}): {yanit.text[:300]}")
    return yanit.json()["choices"][0]["message"]["content"].strip()


def _call_ollama(sistem: str, kullanici: str, model: str, base_url: str) -> str:
    url = base_url.rstrip("/") + "/api/chat"
    govde = {
        "model": model,
        "stream": False,
        "options": {"temperature": 0.1},
        "messages": [
            {"role": "system", "content": sistem},
            {"role": "user", "content": kullanici},
        ],
    }
    yanit = requests.post(url, json=govde, timeout=120)
    if yanit.status_code != 200:
        raise RuntimeError(f"Ollama hatası ({yanit.status_code}): {yanit.text[:300]}")
    return yanit.json()["message"]["content"].strip()


def detect_llm_backend() -> tuple[str, Callable[[str, str], str]]:
    """Ortam değişkenlerine (.env) bakarak uygun LLM çağırıcısını seçer."""
    gemini_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if gemini_key:
        model = (os.getenv("GEMINI_MODEL") or config.GEMINI_MODEL).strip()
        return f"gemini/{model}", lambda s, k: _call_gemini(s, k, gemini_key, model)

    groq_key = (os.getenv("GROQ_API_KEY") or "").strip()
    if groq_key:
        model = (os.getenv("GROQ_MODEL") or config.GROQ_MODEL).strip()
        return f"groq/{model}", lambda s, k: _call_openai_compatible(
            s, k, groq_key, "https://api.groq.com/openai/v1", model
        )

    openai_key = (os.getenv("OPENAI_API_KEY") or "").strip()
    if openai_key:
        base_url = (os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1").strip()
        model = (os.getenv("OPENAI_MODEL") or "gpt-4o-mini").strip()
        return f"openai/{model}", lambda s, k: _call_openai_compatible(s, k, openai_key, base_url, model)

    # API anahtarı yoksa yerel Ollama'yı dene
    ollama_url = (os.getenv("OLLAMA_URL") or config.OLLAMA_URL).strip()
    ollama_model = (os.getenv("OLLAMA_MODEL") or config.OLLAMA_MODEL).strip()
    try:
        r = requests.get(ollama_url.rstrip("/") + "/api/tags", timeout=2)
        if r.status_code == 200:
            return f"ollama/{ollama_model}", lambda s, k: _call_ollama(s, k, ollama_model, ollama_url)
    except Exception:
        pass

    raise RuntimeError(
        "LLM yapılandırılmadı. .env dosyasına GEMINI_API_KEY (veya GROQ_API_KEY / OPENAI_API_KEY) "
        "ekleyin ya da yerel Ollama sunucusunu başlatın. Örnek için .env.example dosyasına bakın."
    )


def _cevap_bulunamadi_mi(cevap: str) -> bool:
    """LLM cevabı 'bilgi dokümanda yok' anlamına mı geliyor?"""
    kucuk = cevap.replace("İ", "i").replace("I", "ı").lower().strip()
    if not kucuk:
        return True
    kesin_isaretler = (
        "dokümanda bulunamadı",
        "dokümanlarda bulunamadı",
        "kaynaklarda bulunamadı",
        "kaynaklarda yer almamaktadır",
        "bilgi bulunamadı",
    )
    if any(i in kucuk for i in kesin_isaretler):
        return True
    # Model kaynak atfı ([1] gibi) yapmadan "belirtilmemiştir" dediyse red sayılır;
    # atıflı gerçek bir cevabın içinde geçiyorsa cevabı çöpe atma.
    return "belirtilmemiştir" in kucuk and not _ATIF_KALIBI.search(cevap)


def _atif_yapilan_kaynaklar(cevap: str, sonuclar: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Cevapta [1], [2] şeklinde atıf yapılan kaynakları ayıklar.
    Model numara yazmayı unutmuşsa (ama cevap ürettiyse) tüm getirilen parçaları döner.
    Her parçanın orijinal sıra numarası (`rank`) korunur.
    """
    numaralar = []
    for eslesme in _ATIF_KALIBI.findall(cevap):
        for parca in eslesme.split(","):
            n = int(parca.strip())
            if 1 <= n <= len(sonuclar) and n not in numaralar:
                numaralar.append(n)
    if numaralar:
        return [{**sonuclar[n - 1], "rank": n} for n in numaralar]
    return [{**s, "rank": i} for i, s in enumerate(sonuclar, start=1)]


class RAGGenerator:
    """Retrieval sonuçlarını LLM'e bağlayıp kaynak gösterimli cevap üretir."""

    def __init__(
        self,
        retriever: Optional[Retriever] = None,
        llm_fn: Optional[Callable[[str, str], str]] = None,
        model_adi: Optional[str] = None,
        min_skor: float = config.MIN_BENZERLIK_ESIGI,
        top_k: int = config.TOP_K,
    ):
        self.retriever = retriever or Retriever()
        if llm_fn is not None:
            self.llm_fn = llm_fn
            self.model_adi = model_adi or "custom-llm"
        else:
            self.model_adi, self.llm_fn = detect_llm_backend()
        self.min_skor = min_skor
        self.top_k = top_k

    def answer(self, soru: str, top_k: Optional[int] = None) -> Dict[str, Any]:
        """Soruyu yanıtlar; cevap, kaynak listesi ve getirilen tüm parçaları döndürür."""
        if not soru or not soru.strip():
            raise ValueError("Soru boş olamaz")
        soru = soru.strip()
        if len(soru) > config.MAX_SORU_UZUNLUGU:
            raise ValueError(f"Soru çok uzun (en fazla {config.MAX_SORU_UZUNLUGU} karakter olabilir)")

        k = top_k or self.top_k
        sonuclar = self.retriever.search(soru, top_k=k)
        en_yuksek = sonuclar[0]["score"] if sonuclar else 0.0

        # Katman 1: Benzerlik eşiği kontrolü (konu dışı sorular LLM'e gitmeden elenir)
        if not sonuclar or en_yuksek < self.min_skor:
            return {
                "soru": soru,
                "cevap": BULUNAMADI_MESAJI,
                "bulundu": False,
                "eleme_nedeni": "benzerlik_esigi",
                "kaynaklar": [],
                "tum_parcalar": sonuclar,
                "en_yuksek_skor": en_yuksek,
                "model": self.model_adi,
            }

        # Katman 2: Sıkı kurallı prompt ile LLM'den cevap üretimi
        kullanici_promptu = build_user_prompt(soru, sonuclar)
        cevap = self.llm_fn(SISTEM_TALIMATI, kullanici_promptu)

        if _cevap_bulunamadi_mi(cevap):
            return {
                "soru": soru,
                "cevap": BULUNAMADI_MESAJI,
                "bulundu": False,
                "eleme_nedeni": "llm_reddetti",
                "kaynaklar": [],
                "tum_parcalar": sonuclar,
                "en_yuksek_skor": en_yuksek,
                "model": self.model_adi,
            }

        kaynaklar = _atif_yapilan_kaynaklar(cevap, sonuclar)
        return {
            "soru": soru,
            "cevap": cevap,
            "bulundu": True,
            "eleme_nedeni": None,
            "kaynaklar": kaynaklar,
            "tum_parcalar": sonuclar,
            "en_yuksek_skor": en_yuksek,
            "model": self.model_adi,
        }


def format_answer_output(sonuc: Dict[str, Any]) -> str:
    """Sonucu terminalde gösterilecek kaynaklı metne dönüştürür."""
    satirlar = [
        f"SORU  : {sonuc['soru']}",
        f"CEVAP : {sonuc['cevap']}",
    ]
    if sonuc["kaynaklar"]:
        satirlar.append("\nKAYNAKLAR:")
        satirlar.append(format_sources(sonuc["kaynaklar"]))
    else:
        neden = sonuc.get("eleme_nedeni") or "-"
        satirlar.append(f"\n(Kaynak gösterilmedi — neden: {neden}, en yüksek skor: {sonuc['en_yuksek_skor']:.3f})")
    return "\n".join(satirlar)


if __name__ == "__main__":
    soru = " ".join(sys.argv[1:]) or "Bilgi edinme başvurusuna kaç iş günü içinde cevap verilir?"
    rag = RAGGenerator()
    print(format_answer_output(rag.answer(soru)))
