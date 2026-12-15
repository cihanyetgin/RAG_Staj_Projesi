"""
=============================================================================
MODÜL: document_loader.py
AÇIKLAMA: PDF, Word (.docx) ve TXT dokümanlarını okuyup metin ve kaynak 
          bilgisi (metadata: sayfa no, dosya adı) çıkaran modül.
YAZAR: Cihan Yetgin (RAG Staj Projesi)
=============================================================================
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Any
import pymupdf  # PDF okumak için (PyMuPDF kütüphanesi)
import docx    # Word (.docx) okumak için (python-docx kütüphanesi)


def clean_text(text: str) -> str:
    """
    Ham metindeki gereksiz boşlukları, satır atlamalarını ve bozuklukları temizler.
    
    Örnek:
        "Merhaba    dünya\n\n\n  nasılsın?" -> "Merhaba dünya\nnasılsın?"
    """
    if not text:
        return ""

    # PDF'lerde satır sonu tirelemesinden kalan görünmez "soft hyphen" (U+00AD)
    # ve sıfır genişlikli boşluk karakterlerini sil
    text = text.replace("\u00ad", "").replace("\u200b", "")
    # Sayfa numarası gibi tek başına duran form-feed karakterini boşluğa çevir
    text = text.replace("\x0c", "\n")
    
    # Çoklu yatay boşlukları tek boşluğa indir
    text = re.sub(r'[ \t]+', ' ', text)
    # 3 veya daha fazla ardışık satır atlamasını çift satır atlamasına indir
    text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
    # Baş ve sondaki gereksiz boşlukları kırp
    return text.strip()


def load_pdf(file_path: str) -> List[Dict[str, Any]]:
    """
    Bir PDF dosyasını sayfa sayfa okur.
    Her sayfayı ayrı bir parça ve metadata (sayfa numarası, kaynak) ile döndürür.
    
    Neden sayfa sayfa okuyoruz?
    -> Çünkü RAG sisteminde cevabı verirken "Bu bilgi Sayfa 2'de geçiyor" diyebilmek
       için sayfa numarasını en baştan kaydetmemiz gerekir!
    """
    documents = []
    path_obj = Path(file_path)
    file_name = path_obj.name

    try:
        pdf = pymupdf.open(file_path)
        for page_num in range(len(pdf)):
            page = pdf[page_num]
            text = page.get_text()
            cleaned = clean_text(text)

            if cleaned:  # Sayfa boş değilse ekle
                documents.append({
                    "content": cleaned,
                    "metadata": {
                        "source": file_name,
                        "file_path": str(path_obj.resolve()),
                        "page": page_num + 1,  # İnsanlar için 1'den başlatıyoruz
                        "file_type": "pdf"
                    }
                })
        pdf.close()
    except Exception as e:
        print(f"[HATA] PDF okunurken sorun oluştu ({file_name}): {e}")

    return documents


def load_docx(file_path: str) -> List[Dict[str, Any]]:
    """
    Bir Word (.docx) dosyasındaki paragrafları okur ve temizler.
    """
    documents = []
    path_obj = Path(file_path)
    file_name = path_obj.name

    try:
        doc = docx.Document(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        full_text = "\n\n".join(paragraphs)
        cleaned = clean_text(full_text)

        if cleaned:
            documents.append({
                "content": cleaned,
                "metadata": {
                    "source": file_name,
                    "file_path": str(path_obj.resolve()),
                    "page": 1,  # Word dokümanlarında sayfa kavramı paragraflardan oluşur
                    "file_type": "docx"
                }
            })
    except Exception as e:
        print(f"[HATA] Word dosyası okunurken sorun oluştu ({file_name}): {e}")

    return documents


def load_txt(file_path: str) -> List[Dict[str, Any]]:
    """
    Bir düz metin (.txt) dosyasını okur ve temizler.
    """
    documents = []
    path_obj = Path(file_path)
    file_name = path_obj.name

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
        cleaned = clean_text(text)

        if cleaned:
            documents.append({
                "content": cleaned,
                "metadata": {
                    "source": file_name,
                    "file_path": str(path_obj.resolve()),
                    "page": 1,
                    "file_type": "txt"
                }
            })
    except UnicodeDecodeError:
        # Eğer UTF-8 ile açılmazsa Türkçe Windows kodlamasını (cp1254) dene
        try:
            with open(file_path, "r", encoding="cp1254") as f:
                text = f.read()
            cleaned = clean_text(text)
            if cleaned:
                documents.append({
                    "content": cleaned,
                    "metadata": {
                        "source": file_name,
                        "file_path": str(path_obj.resolve()),
                        "page": 1,
                        "file_type": "txt"
                    }
                })
        except Exception as e:
            print(f"[HATA] TXT okunurken kodlama hatası ({file_name}): {e}")
    except Exception as e:
        print(f"[HATA] TXT dosyası okunurken sorun oluştu ({file_name}): {e}")

    return documents


def load_document(file_path: str) -> List[Dict[str, Any]]:
    """
    Dosyanın uzantısına göre (.pdf, .docx, .txt) doğru okuyucuyu otomatik seçer.
    """
    ext = Path(file_path).suffix.lower()
    
    if ext == ".pdf":
        return load_pdf(file_path)
    elif ext == ".docx":
        return load_docx(file_path)
    elif ext == ".txt":
        return load_txt(file_path)
    else:
        print(f"[UYARI] Desteklenmeyen dosya türü: {file_path}")
        return []


def load_directory(dir_path: str) -> List[Dict[str, Any]]:
    """
    Verilen klasördeki tüm PDF, DOCX ve TXT dosyalarını tarayıp okur.
    Tüm dokümanları tek bir liste halinde döndürür.
    """
    supported_extensions = {".pdf", ".docx", ".txt"}
    all_docs = []
    
    folder = Path(dir_path)
    if not folder.exists() or not folder.is_dir():
        print(f"[HATA] Klasör bulunamadı: {dir_path}")
        return []

    for file_path in folder.iterdir():
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            docs = load_document(str(file_path))
            all_docs.extend(docs)
            print(f"✓ Yüklendi: {file_path.name} ({len(docs)} sayfa/parça)")

    return all_docs


# =============================================================================
# MODÜLÜ DOĞRUDAN ÇALIŞTIRMA TESTİ (python src/document_loader.py)
# =============================================================================
if __name__ == "__main__":
    print("--- DOKÜMAN YÜKLEYİCİ TESTİ BAŞLATILIYOR ---\n")
    proje_dizini = Path(__file__).resolve().parent.parent
    data_klasoru = proje_dizini / "data"

    yuklenenler = load_directory(str(data_klasoru))
    print(f"\nToplam okunan sayfa/bölüm sayısı: {len(yuklenenler)}\n")

    for idx, doc in enumerate(yuklenenler, 1):
        print("=" * 60)
        print(f"DOKÜMAN #{idx}")
        print(f"Kaynak Dosya : {doc['metadata']['source']}")
        print(f"Sayfa No     : {doc['metadata']['page']}")
        print(f"Dosya Türü   : {doc['metadata']['file_type']}")
        print("İçerik Özeti (İlk 150 karakter):")
        print(f"  \"{doc['content'][:150]}...\"")
    print("=" * 60)
