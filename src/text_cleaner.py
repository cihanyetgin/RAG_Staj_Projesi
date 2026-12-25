"""
=============================================================================
MODÜL: text_cleaner.py
AÇIKLAMA: Dokümandan çıkan ham metni temizleyen yardımcı fonksiyonlar.
          (Staj planı 7. gün: boşluklar, sayfa sonları, özel karakterler,
          tekrar eden başlık/altlıklar)

Neden temizliyoruz?
  Ham metinde gereksiz boşluk, sayfa numarası, her sayfada tekrar eden
  başlık gibi "çöp" olur. Bunlar chunk'lara karışırsa arama sonuçlarını
  bozar. Örneğin her sayfanın altında "Sayfa 3" yazıyorsa, bu yazı anlamsız
  yere chunk'ların içinde yer alır.
=============================================================================
"""

import re
from collections import Counter
from math import ceil
from typing import List

# "Sayfa 3", "Page 3", "3 / 10", "- 3 -" veya tek başına en fazla 3 haneli sayı
_PAGE_NUMBER_LINE = re.compile(
    r"^\s*(?:(?:sayfa|page|s\.)\s*)?\d{1,3}(?:\s*/\s*\d{1,3})?\s*$"
    r"|^\s*[-–—]\s*\d{1,3}\s*[-–—]\s*$",
    re.IGNORECASE,
)

# Görünmeyen kontrol karakterleri (satır sonu ve sekme hariç)
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0e-\x1f\x7f]")


def clean_text(text: str) -> str:
    """
    Tek bir metindeki gereksiz boşlukları ve bozuk karakterleri temizler.

    Yaptıkları:
      - Windows satır sonlarını (\\r\\n) tek tipe çevirir
      - PDF'lerden gelen görünmez karakterleri siler (soft hyphen, sıfır genişlikli boşluk)
      - Üst üste gelen boşlukları tek boşluğa indirir
      - Satır başı/sonundaki boşlukları siler
      - 2'den fazla boş satırı 1 boş satıra indirir

    Örnek:
        "Merhaba    dünya\\n\\n\\n\\n  nasılsın?" -> "Merhaba dünya\\n\\nnasılsın?"
    """
    if not text:
        return ""

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\x0c", "\n")  # sayfa sonu karakteri
    text = text.replace("\u00ad", "").replace("\u200b", "")  # görünmez karakterler
    text = text.replace("\xa0", " ")  # bölünmez boşluk -> normal boşluk
    text = _CONTROL_CHARS.sub("", text)

    text = re.sub(r"[ \t]+", " ", text)
    text = "\n".join(line.strip() for line in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def normalize_for_match(text: str) -> str:
    """
    Metinleri karşılaştırmak için sadeleştirir: Türkçe'ye uygun küçük harf
    (İ→i, I→ı), tek tip kesme işareti ve tek boşluk. Test sorularındaki
    "anahtar ifade"nin chunk içinde geçip geçmediğini kontrol etmek için kullanılır.
    """
    text = text.replace("İ", "i").replace("I", "ı").lower()
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(text.split())


def remove_page_numbers(text: str) -> str:
    """
    Sadece sayfa numarasından oluşan satırları siler.
    Örnek satırlar: "3", "Sayfa 4", "2 / 10", "- 5 -"
    """
    lines = [line for line in text.split("\n") if not _PAGE_NUMBER_LINE.match(line)]
    return "\n".join(lines)


def _normalize(line: str) -> str:
    """Satırları karşılaştırmak için: Türkçe küçük harf yap, rakamları '#' yap.
    Böylece 'Sayfa 1' ve 'Sayfa 2' aynı satır sayılır."""
    kucuk = line.strip().replace("İ", "i").replace("I", "ı").lower()
    return re.sub(r"\d+", "#", kucuk)


def remove_repeated_lines(
    pages: List[str],
    edge_lines: int = 12,
    min_pages: int = 3,
    min_ratio: float = 0.6,
    max_len: int = 140,
) -> List[str]:
    """
    Her sayfada tekrar eden başlık ve altlıkları (header/footer) siler.

    Mantık:
      1. Her sayfanın ilk ve son kenar satırlarına bakılır (en fazla `edge_lines`
         veya sayfa uzunluğunun üçte biri kadar; böylece kısa sayfalarda bile
         ortadaki gövde metnine dokunulmaz).
      2. Bir satır sayfaların en az %60'ında (ve en az 3 sayfada) görünüyorsa
         "tekrar eden satır" sayılır.
      3. Bu satırlar sadece sayfa kenarlarındaysa silinir. Sayfanın ortasındaki
         metne dokunulmaz.

    Not: En az 3 sayfa gerekir. 1-2 sayfalık dokümanda tekrar tespit edilemez.
    """
    if len(pages) < min_pages:
        return pages

    def edge_indexes(lines: List[str]) -> set:
        filled = [i for i, line in enumerate(lines) if line.strip()]
        n = min(edge_lines, max(1, len(filled) // 3))
        return set(filled[:n] + filled[-n:])

    # 1) Hangi satır kaç sayfanın kenarında geçiyor?
    counts = Counter()
    for page in pages:
        lines = page.split("\n")
        found = {
            _normalize(lines[i])
            for i in edge_indexes(lines)
            if len(lines[i].strip()) <= max_len
        }
        counts.update(found)

    threshold = max(min_pages, ceil(len(pages) * min_ratio))
    repeated = {line for line, count in counts.items() if count >= threshold}
    if not repeated:
        return pages

    # 2) Tekrar eden satırları kenarlardan sil
    result = []
    for page in pages:
        lines = page.split("\n")
        edges = edge_indexes(lines)
        kept = [
            line
            for i, line in enumerate(lines)
            if not (i in edges and _normalize(line) in repeated)
        ]
        result.append("\n".join(kept))
    return result
