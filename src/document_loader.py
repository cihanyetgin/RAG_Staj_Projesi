"""
=============================================================================
MODÜL: document_loader.py
AÇIKLAMA: PDF, Word (.docx) ve TXT dokümanlarını okuyup metin ve kaynak
          bilgisi (metadata: sayfa no, dosya adı) çıkaran modül.
          Metin temizleme işi text_cleaner.py modülündedir.
YAZAR: Cihan Yetgin (RAG Staj Projesi)
=============================================================================
"""

from pathlib import Path
from typing import Any, Dict, List

import docx    # Word (.docx) okumak için (python-docx kütüphanesi)
import pymupdf  # PDF okumak için (PyMuPDF kütüphanesi)
from docx.table import Table
from docx.text.paragraph import Paragraph

from text_cleaner import clean_text, remove_page_numbers, remove_repeated_lines


def _make_document(text: str, path: Path, page: int, file_type: str) -> Dict[str, Any]:
    """Metni, kaynak bilgisini (metadata) ile birlikte tek bir sözlüğe koyar."""
    return {
        "content": text,
        "metadata": {
            "source": path.name,              # dosya adı
            "file_path": str(path.resolve()),  # tam yol
            "page": page,                      # sayfa numarası (1'den başlar)
            "file_type": file_type,            # pdf / docx / txt
        },
    }


def load_pdf(file_path: str) -> List[Dict[str, Any]]:
    """
    PDF'i sayfa sayfa okur. Her sayfa ayrı bir parça olur ve sayfa numarası
    metadata'da saklanır (kaynak gösterimi için gerekli).

    Sıra: ham metin -> tekrar eden başlık/altlık sil -> sayfa no sil -> temizle
    """
    path = Path(file_path)
    try:
        pdf = pymupdf.open(file_path)
        raw_pages = [page.get_text() for page in pdf]
        pdf.close()
    except Exception as e:
        print(f"[HATA] PDF okunurken sorun oluştu ({path.name}): {e}")
        return []

    raw_pages = remove_repeated_lines(raw_pages)

    documents = []
    for page_number, raw in enumerate(raw_pages, start=1):
        text = clean_text(remove_page_numbers(raw))
        if text:  # boş sayfaları atla, ama numaralandırma bozulmaz
            documents.append(_make_document(text, path, page_number, "pdf"))
    return documents


def _table_to_text(table) -> str:
    """
    Word tablosunu satır satır metne çevirir. Hücreler " | " ile ayrılır.
    Birleştirilmiş hücreler python-docx'te aynı hücre birden fazla sütunda
    görünür. Bunları bir kez yazarız. Ama yan yana duran iki ayrı hücrenin
    metni aynıysa (örn. "10 | 10") ikisi de yazılır.
    """
    lines = []
    for row in table.rows:
        cells = []
        previous = None
        for cell in row.cells:
            if previous is not None and cell._tc is previous:
                continue  # aynı (birleştirilmiş) hücre
            previous = cell._tc
            text = " ".join(cell.text.split())
            if text:
                cells.append(text)
        if cells:
            lines.append(" | ".join(cells))
    return "\n".join(lines)


def load_docx(file_path: str) -> List[Dict[str, Any]]:
    """
    Word dosyasındaki paragrafları ve tabloları dosyadaki sırasıyla okur.
    Word'de sayfa sınırı dosyada kayıtlı olmadığı için tüm doküman
    "sayfa 1" olarak kaydedilir.

    Tabloları da okumak önemli: Yönetmeliklerde süreler, limitler ve cezalar
    çoğu zaman tablolarda yazılıdır.
    """
    path = Path(file_path)
    try:
        document = docx.Document(file_path)
    except Exception as e:
        print(f"[HATA] Word dosyası okunurken sorun oluştu ({path.name}): {e}")
        return []

    blocks = []
    for child in document.element.body.iterchildren():
        if child.tag.endswith("}p"):
            text = Paragraph(child, document).text
        elif child.tag.endswith("}tbl"):
            text = _table_to_text(Table(child, document))
        else:
            continue
        if text.strip():
            blocks.append(text)

    text = clean_text("\n\n".join(blocks))
    return [_make_document(text, path, 1, "docx")] if text else []


def load_txt(file_path: str) -> List[Dict[str, Any]]:
    """
    Düz metin dosyasını okur. Önce UTF-8 dener, olmazsa Türkçe Windows
    kodlaması olan cp1254'ü dener.
    """
    path = Path(file_path)
    raw = None
    for encoding in ("utf-8", "cp1254"):
        try:
            raw = path.read_text(encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
        except Exception as e:
            print(f"[HATA] TXT dosyası okunurken sorun oluştu ({path.name}): {e}")
            return []

    if raw is None:
        print(f"[HATA] TXT dosyasının kodlaması anlaşılamadı: {path.name}")
        return []

    text = clean_text(raw)
    return [_make_document(text, path, 1, "txt")] if text else []


def load_document(file_path: str) -> List[Dict[str, Any]]:
    """Dosya uzantısına (.pdf, .docx, .txt) göre doğru okuyucuyu seçer."""
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        return load_pdf(file_path)
    if extension == ".docx":
        return load_docx(file_path)
    if extension == ".txt":
        return load_txt(file_path)

    print(f"[UYARI] Desteklenmeyen dosya türü: {file_path}")
    return []


def load_directory(dir_path: str, verbose: bool = True) -> List[Dict[str, Any]]:
    """Klasördeki tüm PDF, DOCX ve TXT dosyalarını okur (alfabetik sırayla)."""
    supported = {".pdf", ".docx", ".txt"}
    folder = Path(dir_path)

    if not folder.is_dir():
        print(f"[HATA] Klasör bulunamadı: {dir_path}")
        return []

    all_documents = []
    for file_path in sorted(folder.iterdir()):
        if file_path.is_file() and file_path.suffix.lower() in supported:
            documents = load_document(str(file_path))
            all_documents.extend(documents)
            if verbose:
                print(f"✓ Yüklendi: {file_path.name} ({len(documents)} sayfa/parça)")

    return all_documents


# =============================================================================
# Doğrudan çalıştırma testi:  python src/document_loader.py
# =============================================================================
if __name__ == "__main__":
    print("--- DOKÜMAN YÜKLEYİCİ TESTİ ---\n")
    data_folder = Path(__file__).resolve().parent.parent / "data"

    loaded = load_directory(str(data_folder))
    print(f"\nToplam okunan sayfa/bölüm sayısı: {len(loaded)}\n")
    print("Her dokümandan örnek metin (1. sayfa):")

    shown = set()
    for item in loaded:
        meta = item["metadata"]
        if meta["source"] in shown:
            continue
        shown.add(meta["source"])
        onizleme = " ".join(item["content"].split())[:130]
        print("=" * 60)
        print(f"[{meta['file_type']}]  {meta['source']}  (sayfa {meta['page']})")
        print(f'  "{onizleme}..."')
    print("=" * 60)
