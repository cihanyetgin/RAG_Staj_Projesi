# Hafta 1 - Ek 2: Araç Karşılaştırması ve Mimari

**Öğrenci:** Cihan Yetgin

## 1. Araç karşılaştırma tablosu

Her bileşen için seçenekleri karşılaştırdım ve neden seçtiğimi yazdım.

| Bileşen | Seçenekler | Seçtiğim | Neden? |
|---|---|---|---|
| Dil | Python | **Python** | RAG araçlarının hepsi Python'da. Stajın planında da önerilmiş. |
| PDF okuma | PyMuPDF, pdfplumber | **PyMuPDF** | Hızlı. Sayfa sayfa okuması ve sayfa numarasını vermesi kolay. pdfplumber tablolarda iyi ama daha yavaş. |
| Word okuma | python-docx | **python-docx** | `.docx` dosyaları için standart kütüphane. |
| RAG çatısı | LangChain, LlamaIndex | **LangChain** | Kullanan çok kişi var, öğrenmek için çok örnek ve anlatım var. LlamaIndex de uygun ama LangChain'i öğrenmek benim için daha kolay. |
| Vektör veritabanı | ChromaDB, FAISS | **ChromaDB** | Kurması kolay. Veriyi diske kaydediyor ve chunk bilgilerini (metadata) de saklıyor. FAISS çok hızlı ama bunlar için ekstra kod gerekiyor. |
| Arayüz | Streamlit, FastAPI | **Streamlit** | Az kodla hızlı bir arayüz yapılıyor. Demo için yeterli. |
| Kod yönetimi | Git, GitHub | **Git + GitHub** | Planda istenmiş. Hoca kodu GitHub'dan görebilir. |
| Embedding modeli | Çok dilli modeller | **Karar verilmedi** | 3. haftada Türkçe örneklerle deneyip seçeceğim. |
| Dil modeli (LLM) | API veya yerel model | **Karar verilmedi** | 4. haftada maliyet, hız ve Türkçe kalitesine bakıp seçeceğim. |

Embedding modelini ve dil modelini bilerek erteledim. Şimdi tahminle seçmek yerine, deneyip sonuçlara bakarak seçmenin daha doğru olacağını düşündüm.

## 2. Sistem mimarisi

[[RESIM: mimari_diyagrami.png | Sistemin genel mimarisi (yeşil: yazıldı, gri: henüz yazılmadı)]]

## 3. Modüller

| Modül | Aldığı | Verdiği | Hafta |
|---|---|---|---|
| `document_loader.py` | Dosya yolu | Sayfa sayfa metin ve kaynak bilgisi | 2 |
| `text_cleaner.py` | Ham metin | Temizlenmiş metin | 2 |
| `chunker.py` | Sayfalar | Kaynak bilgili chunk listesi | 2 |
| `embedder.py` | Chunk metinleri | Vektörler | 3 |
| `retriever.py` | Soru | En benzer chunk'lar ve skorları | 3 |
| `generator.py` | Soru ve chunk'lar | Kaynaklı cevap | 4 |
| `ui.py` | Kullanıcının işlemleri | Web arayüzü | 5 |

Planda `text_cleaner.py` yoktu. Temizleme kodlarının `document_loader.py` içinde dağınık kalmasını istemedim, ayrı bir dosyaya aldım.

## 4. Her chunk'ın taşıdığı bilgi (metadata)

Cevapta "bu bilgi şu dosyanın şu sayfasından" diyebilmek için her chunk'ın yanında kimlik bilgileri tutulur:

```
{
  "content": "Ödünç alınan kitabın süresi ... en fazla 2 kez uzatılabilir.",
  "metadata": {
    "source": "ornek_kutuphane_yonergesi.txt",
    "page": 1,
    "chunk_index": 4,
    "section": "4. SÜRE UZATMA VE GECİKME"
  }
}
```
