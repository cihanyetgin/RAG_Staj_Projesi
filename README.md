# RAG Tabanlı Doküman Soru-Cevap Sistemi

PDF, Word ve TXT dokümanlarına soru sorup cevabı **kaynağıyla birlikte** (dosya adı, sayfa, bölüm) gösteren bir sistem. Staj projesi olarak geliştiriliyor.

## Proje durumu

Staj haftada 2 gün (Pazartesi, Salı) sürüyor. 30 günlük plan bu yüzden 15 staj haftasına yayılıyor. Aşağıdaki tabloda "plan günü" stajın 30 günlük planındaki sıra numarasıdır.

| Staj haftası | Plan günleri | Konu | Durum |
|---|---|---|---|
| 1 | 1-2 | RAG mantığı, kavram araştırması | Tamamlandı, rapor hazır |
| 2 | 3-4 | Araç seçimi, ortam kurulumu, Git | Tamamlandı, rapor hazır |
| 3 | 5-6 | Mimari, doküman okuma | Tamamlandı, rapor hazır |
| 4 | 7-8 | Temizleme, chunking | Kod yazıldı, rapor taslak |
| 5 | 9-10 | Metadata, tek akış, testler | Kod yazıldı, rapor taslak |
| 6+ | 11-30 | Embedding, ChromaDB, retriever, LLM, arayüz, test, rapor | Başlanmadı |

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
├── data/                     Kurumsal ve akademik dokümanlar (PDF, DOCX, TXT)
├── tests/                    Otomatik testler
├── scripts/                  Deney betikleri (chunk boyutu deneyi)
├── docs/raporlar/            Haftalık ilerleme raporları (PDF)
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
```

## Chunk (parça) yapısı

Her parça, kaynağını gösterebilmek için kimlik bilgisiyle birlikte tutulur:

```python
{
    "content": "Madde 11- Kurum ve kuruluşlar, başvuru üzerine istenen bilgi veya belgeye erişimi onbeş iş günü içinde sağlarlar...",
    "metadata": {
        "source": "bilgi_edinme_hakki_kanunu_4982.txt",   # dosya adı
        "page": 1,                                         # sayfa
        "chunk_index": 17,                                 # dosyadaki sırası
        "chunk_id": "bilgi_edinme_hakki_kanunu_4982.txt#17",
        "section": "ÜÇÜNCÜ BÖLÜM",                         # bölüm başlığı
        "char_count": 492,
    },
}
```

## Raporlar

Haftalık ilerleme raporları `docs/raporlar/` klasöründe PDF olarak yer almaktadır.

## Teknolojiler

Python, PyMuPDF, python-docx, LangChain, ChromaDB, Streamlit.
Embedding modeli ve dil modeli (LLM) plandaki 11. ve 17. günlerde seçilecek.
