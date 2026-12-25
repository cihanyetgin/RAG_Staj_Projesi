# RAG Tabanlı Doküman Soru-Cevap Sistemi

PDF, Word ve TXT dokümanlarına soru sorup cevabı **kaynağıyla birlikte** (dosya adı, sayfa, bölüm) gösteren bir sistem. Staj projesi olarak geliştiriliyor.

## Proje durumu

Staj haftada 2 gün (Pazartesi, Salı) sürüyor. 30 günlük plan bu yüzden 15 staj haftasına yayılıyor. Aşağıdaki tabloda "plan günü" stajın 30 günlük planındaki sıra numarasıdır.

| Staj haftası | Plan günleri | Konu | Durum |
|---|---|---|---|
| 1 | 1-2 | RAG mantığı, kavram araştırması | Tamamlandı, rapor hazır |
| 2 | 3-4 | Araç seçimi, ortam kurulumu, Git | Tamamlandı, rapor hazır |
| 3 | 5-6 | Mimari, doküman okuma | Tamamlandı, rapor hazır |
| 4 | 7-8 | Temizleme, chunking | Tamamlandı |
| 5 | 9-10 | Metadata, tek akış, testler | Tamamlandı |
| 6-8 | 11-15 | Embedding seçimi, ChromaDB indeksleme, retriever, retrieval testi | Tamamlandı |
| 8-10 | 16-20 | Prompt, LLM entegrasyonu, kaynak gösterimi, halüsinasyon testi | Kod ve testler hazır (LLM bağlantısı bekleniyor) |
| 11-15 | 21-30 | Streamlit arayüzü, 30 soruluk değerlendirme, teknik rapor, demo | Sırada |

## Nasıl çalışıyor?

```
Doküman -> okuma ve temizleme -> parçalama -> vektöre çevirme -> ChromaDB
                                                                    |
Soru -> en benzer parçaları bul <-----------------------------------+
     -> cevap üret -> cevap + kaynak
```

Şu an yazılmış olanlar: okuma, temizleme, parçalama, embedding, ChromaDB indeksleme, arama (`retriever`), prompt ve kaynaklı cevap üretimi (`generator`).

## Klasörler

```
RAG_Staj_Projesi/
├── src/                      Kaynak kodlar
│   ├── config.py             Ortak ayarlar (model, chunk, top-k, eşik)
│   ├── document_loader.py    PDF / Word (tablolar dahil) / TXT okur
│   ├── text_cleaner.py       Metni temizler (boşluk, sayfa no, tekrar eden başlık)
│   ├── chunker.py            Metni parçalara böler, kaynak bilgisi (metadata) ekler
│   ├── embedder.py           Metni embedding vektörüne çevirir (multilingual-e5-small)
│   ├── indexer.py            Tek komutla indeksleme akışı (ChromaDB)
│   ├── retriever.py          Soruya en benzer parçaları getirir
│   ├── prompt.py             Sıkı kurallı prompt şablonu ve kaynak biçimi
│   ├── generator.py          LLM ile kaynaklı cevap üretimi ve halüsinasyon koruması
│   └── main.py               Komut satırı soru-cevap akışı
├── data/                     Kurumsal ve akademik dokümanlar (5 gerçek doküman)
├── tests/                    Otomatik testler (48 test) ve 36 soruluk test seti
├── scripts/                  Deney ve değerlendirme betikleri (gün 8, 11, 15, 20)
├── docs/raporlar/            Haftalık ilerleme raporları (PDF)
├── .env.example              LLM API anahtarı şablonu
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
python src/indexer.py                                        # 1. dokümanları ChromaDB'ye indeksle
python src/retriever.py "Staj yeri bulma sorumluluğu kime?"  # 2. sadece arama (retrieval) dene
python src/main.py "Bilgi edinme başvurusu kaç iş günü?"     # 3. kaynaklı soru-cevap (LLM ile)
python -m unittest discover -s tests -v                      # tüm birim testleri (48 test)
python scripts/gun11_embedding_karsilastirma.py              # embedding modeli karşılaştırması
python scripts/gun15_retrieval_testi.py                      # 30+6 soruluk retrieval testi
python scripts/gun20_rag_testi.py                            # 30+6 soruluk uçtan uca RAG testi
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

Python, PyMuPDF, python-docx, sentence-transformers (`intfloat/multilingual-e5-small`), ChromaDB, LangChain, Streamlit, Gemini / Groq / Ollama LLM desteği.
