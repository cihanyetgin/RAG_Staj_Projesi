"""
=============================================================================
MODÜL: chunker.py
AÇIKLAMA: Okunan dokümanları küçük parçalara (chunk) böler ve her parçaya
          kaynak bilgisi (metadata) ekler.
          (Staj planı 8-10. gün)

Neden parçalıyoruz?
  Bir sayfa binlerce karakter olabilir. Soruyla alakalı olan genelde sadece
  1-2 cümledir. Küçük parçalara bölersek:
    - Arama daha isabetli olur (sadece alakalı parça bulunur)
    - LLM'e az ve öz bilgi gönderilir
    - Cevabın hangi bölümden geldiğini gösterebiliriz

İki strateji var:
  "fixed"     -> Metni sabit uzunlukta keser (kelimeyi ortadan bölmez).
                 Parçalar arasında "overlap" (örtüşme) bırakır.
  "paragraph" -> Başlık ve paragraf sınırlarına saygı duyar. Küçük
                 paragrafları birleştirir, çok uzun paragrafı keser.
=============================================================================
"""

import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from document_loader import load_directory, load_document

STRATEGIES = ("fixed", "paragraph")

# Başlık örnekleri: "1. AMAÇ", "2.1. Alt Başlık", "Bölüm 3: Güvenilirlik", "BİRİNCİ BÖLÜM"
_HEADING_PATTERN = re.compile(
    r"^(?:\d+(?:\.\d+)*[.)]\s+\S.*"
    r"|Bölüm\s+\d+\s*[:.\-]\s*\S.*"
    r"|(?:BİRİNCİ|İKİNCİ|ÜÇÜNCÜ|DÖRDÜNCÜ|BEŞİNCİ|ALTINCI|YEDİNCİ|SEKİZİNCİ|DOKUZUNCU|ONUNCU|GEÇİCİ|SON)\s+BÖLÜM)$",
    re.IGNORECASE,
)


# -----------------------------------------------------------------------------
# Başlık (bölüm) tespiti
# -----------------------------------------------------------------------------
def is_heading(line: str) -> bool:
    """Satır bir bölüm başlığı mı? (kısa, numaralı ve cümle gibi bitmiyor)"""
    stripped = line.strip()
    if not stripped or len(stripped) > 90:
        return False
    if stripped.endswith((".", ";", ",", ":")):
        return False
    return bool(_HEADING_PATTERN.match(stripped))


def find_headings(text: str) -> List[Tuple[int, str]]:
    """Metindeki başlıkları (başlangıç konumu, başlık metni) olarak listeler."""
    headings = []
    position = 0
    for line in text.split("\n"):
        if is_heading(line):
            headings.append((position, line.strip()))
        position += len(line) + 1  # +1: satır sonu karakteri
    return headings


# -----------------------------------------------------------------------------
# Strateji 1: sabit uzunluk + overlap
# -----------------------------------------------------------------------------
def _check_params(chunk_size: int, overlap: int) -> None:
    if chunk_size <= 0:
        raise ValueError("chunk_size 0'dan büyük olmalı")
    if not 0 <= overlap < chunk_size:
        raise ValueError("overlap 0 ile chunk_size arasında olmalı")


def _fixed_spans(text: str, chunk_size: int, overlap: int) -> List[Tuple[int, int]]:
    """
    Metni (başlangıç, bitiş) aralıklarına böler.

    Kurallar:
      - Bir parça en fazla chunk_size karakter olur.
      - Kelime ortadan bölünmez: kesim, son boşlukta yapılır.
      - Sonraki parça, öncekinin son `overlap` karakterinden başlar
        (yine kelime başına yuvarlanır).
    """
    _check_params(chunk_size, overlap)
    spans = []
    length = len(text)
    start = 0

    while start < length:
        end = min(start + chunk_size, length)

        # Kelimeyi ortadan bölmemek için son boşluğa/satır sonuna geri çekil
        if end < length:
            cut = max(text.rfind(" ", start, end), text.rfind("\n", start, end))
            if cut > start + chunk_size // 2:
                end = cut

        # Baştaki ve sondaki boşlukları aralığın dışında bırak
        piece = text[start:end]
        left = len(piece) - len(piece.lstrip())
        right = len(piece.rstrip())
        if right > left:
            spans.append((start + left, start + right))

        if end >= length:
            break

        # Sonraki başlangıç: overlap kadar geri git, kelime başına yuvarla
        next_start = end
        if overlap > 0:
            probe = end - overlap
            while probe < end and not text[probe].isspace():
                probe += 1
            if probe < end:
                next_start = probe + 1
        start = max(next_start, start + 1)

    return spans


def chunk_fixed(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """Metni sabit uzunlukta, örtüşmeli parçalara böler."""
    return [text[a:b] for a, b in _fixed_spans(text, chunk_size, overlap)]


# -----------------------------------------------------------------------------
# Strateji 2: başlık / paragraf bazlı
# -----------------------------------------------------------------------------
def _paragraph_blocks(text: str) -> List[Tuple[str, str]]:
    """
    Metni (bölüm başlığı, paragraf metni) çiftlerine ayırır.
    Paragraf, boş satır veya yeni başlık görünce biter.
    """
    blocks = []
    current: List[str] = []
    section = ""          # şu an içinde bulunulan bölüm
    paragraph_section = ""  # mevcut paragrafın ait olduğu bölüm

    def flush():
        if current:
            blocks.append((paragraph_section, "\n".join(current)))
            current.clear()

    for line in text.split("\n"):
        if not line.strip():
            flush()
            continue
        if is_heading(line):
            flush()
            section = line.strip()
        if not current:
            paragraph_section = section
        current.append(line)
    flush()
    return blocks


def _chunk_by_paragraph(text: str, chunk_size: int, overlap: int) -> List[Tuple[str, str]]:
    """
    Paragrafları (bölüm, parça) çiftleri olarak birleştirir/böler.
      - Aynı bölümdeki küçük paragraflar chunk_size dolana kadar birleştirilir.
      - chunk_size'dan uzun paragraf sabit uzunlukla kesilir.
      - Başlıktan önceki kısa giriş metni, ilk bölümle birleştirilir.
    """
    _check_params(chunk_size, overlap)
    chunks: List[Tuple[str, str]] = []
    buffer = ""
    buffer_section = ""

    def flush():
        nonlocal buffer
        if buffer:
            chunks.append((buffer_section, buffer))
            buffer = ""

    for section, paragraph in _paragraph_blocks(text):
        if len(paragraph) > chunk_size:
            flush()
            for a, b in _fixed_spans(paragraph, chunk_size, overlap):
                chunks.append((section, paragraph[a:b]))
            continue

        if buffer:
            fits = len(buffer) + 2 + len(paragraph) <= chunk_size
            same_section = section == buffer_section or buffer_section == ""
            if fits and same_section:
                buffer += "\n\n" + paragraph
                buffer_section = section
                continue
            flush()

        buffer = paragraph
        buffer_section = section

    flush()
    return chunks


# -----------------------------------------------------------------------------
# Ortak giriş noktaları
# -----------------------------------------------------------------------------
def split_into_chunks(
    text: str,
    strategy: str = "paragraph",
    chunk_size: int = 500,
    overlap: int = 50,
) -> List[Tuple[str, str]]:
    """Tek bir metni (bölüm başlığı, chunk metni) listesine böler."""
    if strategy not in STRATEGIES:
        raise ValueError(f"Bilinmeyen strateji: {strategy!r}. Seçenekler: {STRATEGIES}")

    if strategy == "paragraph":
        return _chunk_by_paragraph(text, chunk_size, overlap)

    # strategy == "fixed": her chunk'ın bölümü, başladığı yerdeki bölümdür
    headings = find_headings(text)
    result = []
    for start, end in _fixed_spans(text, chunk_size, overlap):
        section = ""
        for position, title in headings:
            if position <= start:
                section = title
            else:
                break
        result.append((section, text[start:end]))
    return result


def chunk_documents(
    pages: List[Dict[str, Any]],
    strategy: str = "paragraph",
    chunk_size: int = 500,
    overlap: int = 50,
) -> List[Dict[str, Any]]:
    """
    document_loader'dan gelen sayfa listesini chunk listesine çevirir.

    Her chunk şu yapıdadır:
        {
          "content": "chunk metni",
          "metadata": {
              "source": "dosya.pdf",        # dosya adı
              "file_path": "...",           # tam yol
              "page": 2,                    # sayfa numarası
              "file_type": "pdf",
              "chunk_index": 5,             # o dosyadaki sıra no (1'den başlar)
              "chunk_id": "dosya.pdf#5",    # benzersiz kimlik (veritabanı için)
              "section": "3. ÖDÜNÇ ALMA",   # bölüm başlığı ("" = başlık yok)
              "char_count": 312             # chunk uzunluğu
          }
        }
    """
    chunks: List[Dict[str, Any]] = []
    counters: Dict[str, int] = {}
    last_sections: Dict[str, str] = {}  # çok sayfalı PDF'lerde bölüm başlığı sonraki sayfaya taşınır

    for page in pages:
        source = page["metadata"]["source"]
        for section, piece in split_into_chunks(page["content"], strategy, chunk_size, overlap):
            if section:
                last_sections[source] = section
            else:
                section = last_sections.get(source, "")

            counters[source] = counters.get(source, 0) + 1
            index = counters[source]

            metadata = dict(page["metadata"])
            metadata.update(
                chunk_index=index,
                chunk_id=f"{source}#{index}",
                section=section,
                char_count=len(piece),
            )
            chunks.append({"content": piece, "metadata": metadata})

    return chunks


def load_and_chunk(
    path: str,
    strategy: str = "paragraph",
    chunk_size: int = 500,
    overlap: int = 50,
) -> List[Dict[str, Any]]:
    """
    Tek komutla: dosya (veya klasör) oku -> temizle -> chunk'la -> metadata ekle.
    indexer.py indeksleme aşamasında doğrudan bu çıktıyı kullanır.
    """
    target = Path(path)
    if target.is_dir():
        pages = load_directory(str(target), verbose=False)
    else:
        pages = load_document(str(target))
    return chunk_documents(pages, strategy, chunk_size, overlap)


# =============================================================================
# Doğrudan çalıştırma testi:  python src/chunker.py
# =============================================================================
if __name__ == "__main__":
    data_folder = Path(__file__).resolve().parent.parent / "data"
    all_chunks = load_and_chunk(str(data_folder))
    print(f"Toplam chunk sayısı: {len(all_chunks)}\n")
    for item in all_chunks[:3]:
        meta = item["metadata"]
        print(f"[{meta['chunk_id']}] sayfa={meta['page']} bölüm={meta['section']!r}")
        print(f"  {item['content'][:100]!r}...\n")
