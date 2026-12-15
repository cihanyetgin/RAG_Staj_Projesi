# RAG Tabanlı Doküman Soru-Cevap Sistemi

PDF, Word ve TXT dokümanlarına soru sorup cevabı **kaynağıyla birlikte** (dosya adı, sayfa, bölüm) gösteren bir sistem. Staj projesi olarak geliştiriliyor.

## Proje durumu

| Hafta | Konu | Durum |
|---|---|---|
| 1 | RAG mantığı, araç seçimi, ortam kurulumu | Tamamlandı |
| 2 | Doküman okuma, temizleme, chunking, metadata | Tamamlandı |
| 3 | Embedding, ChromaDB, retriever | Sırada |
| 4-6 | Cevap üretimi, arayüz, test ve rapor | Başlanmadı |

## Nasıl çalışıyor?

```
Doküman -> okuma ve temizleme -> parçalama -> vektöre çevirme -> ChromaDB
                                                                    |
Soru -> en benzer parçaları bul <-----------------------------------+
     -> cevap üret -> cevap + kaynak
```

Şu an yazılmış olanlar: okuma, temizleme ve parçalama.

## Klasörler

```
RAG_Staj_Projesi/
├── src/                      Kaynak kodlar
│   ├── document_loader.py    PDF / Word / TXT okur, sayfa bilgisini saklar
│   ├── text_cleaner.py       Metni temizler (boşluk, sayfa no, tekrar eden başlık)
│   ├── chunker.py            Metni parçalara böler, kaynak bilgisi (metadata) ekler
│   └── main.py               Dokümanları okuyup parçalayan örnek akış
├── data/                     Örnek dokümanlar
├── tests/                    Otomatik testler
├── scripts/                  Yardımcı araçlar (deney, rapor üretme)
├── docs/raporlar/            Haftalık raporlar (.md ve .pdf)
└── requirements.txt          Gerekli kütüphaneler
```

## Kurulum

```powershell
# 1. Projeyi indir
git clone https://github.com/cihanyetgin/RAG_Staj_Projesi.git
cd RAG_Staj_Projesi

# 2. Sanal ortam oluştur ve aç
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Kütüphaneleri kur
pip install -r requirements.txt
```

## Çalıştırma

```powershell
python src/main.py                              # dokümanları oku, parçala, özet göster
python -m unittest discover -s tests -v         # testleri çalıştır (38 test)
python scripts/chunk_denemesi.py                # chunk boyutu deneyi
python scripts/rapor_olustur.py                 # raporları PDF'e çevir
```

## Chunk (parça) yapısı

Her parça, kaynağını gösterebilmek için kimlik bilgisiyle birlikte tutulur:

```python
{
    "content": "Ödünç alınan kitabın süresi ... en fazla 2 kez uzatılabilir.",
    "metadata": {
        "source": "ornek_kutuphane_yonergesi.txt",   # dosya adı
        "page": 1,                                    # sayfa
        "chunk_index": 4,                             # dosyadaki sırası
        "chunk_id": "ornek_kutuphane_yonergesi.txt#4",
        "section": "4. SÜRE UZATMA VE GECİKME",       # bölüm başlığı
        "char_count": 424,
    },
}
```

## Raporlar

Haftalık raporlar `docs/raporlar/` klasöründe. `.md` dosyaları kaynak, `.pdf` dosyaları teslim edilecek hâlidir.
Ekran görüntülerini `docs/raporlar/gorseller/` klasörüne koyup `python scripts/rapor_olustur.py` çalıştırınca PDF'lere eklenir.

## Teknolojiler

Python, PyMuPDF, python-docx, LangChain, ChromaDB, Streamlit.
Embedding modeli ve dil modeli (LLM) 3. ve 4. haftada seçilecek.
