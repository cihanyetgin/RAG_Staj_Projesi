# Hafta 1 — Araç Karşılaştırması ve Mimari

> Staj planı 3. ve 5. gün çıktısı.

## 1. Araç karşılaştırma tablosu

| Bileşen | Adaylar | Seçilen | Gerekçe |
|---|---|---|---|
| Dil | Python | **Python** | RAG ekosisteminin tamamı Python'da; staj planında da önerilmiş. |
| PDF okuma | PyMuPDF, pdfplumber | **PyMuPDF** | Sayfa sayfa okuma kolay ve hızlı; sayfa numarası (metadata) doğrudan alınır. pdfplumber tablo çıkarmada güçlü ama daha yavaş. |
| Word okuma | python-docx | **python-docx** | `.docx` için standart kütüphane. |
| RAG çatısı | LangChain, LlamaIndex | **LangChain** | Geniş topluluk, bol örnek, text splitter ve vektör DB entegrasyonları hazır. LlamaIndex daha çok doküman indeksleme odaklı; ikisi de uygun, öğrenme kaynağı bolluğu nedeniyle LangChain. |
| Vektör DB | ChromaDB, FAISS | **ChromaDB** | Kurulumu kolay, diske kalıcı kaydeder, metadata filtreleme destekler. FAISS çok hızlı ama metadata ve kalıcılık için ek kod gerektirir. |
| Embedding | Çok dilli modeller | **Hafta 3'te belirlenecek** | Türkçe desteği deneyle karşılaştırılıp seçilecek. |
| LLM | API veya yerel model | **Hafta 4'te belirlenecek** | Maliyet, hız ve Türkçe kalite karşılaştırılacak. |
| Arayüz | Streamlit, FastAPI | **Streamlit** | Az kodla hızlı prototip; demo için yeterli. |
| Sürüm kontrol | Git + GitHub | **Git + GitHub** | Plan gereği; hocanın kodu görmesi için. |

> Not: Embedding ve LLM seçimleri bilerek ertelendi. Şimdi seçmek yerine, ilgili haftada küçük deneylerle karşılaştırıp gerekçeli seçeceğiz.

## 2. Sistem mimarisi

```mermaid
flowchart TD
    subgraph INDEKSLEME["İndeksleme (bir kere)"]
        A["Doküman: PDF / DOCX / TXT"] --> B["document_loader.py<br/>metin çıkar + temizle"]
        B --> C["chunker.py<br/>parçala + metadata ekle"]
        C --> D["embedder.py<br/>vektöre çevir"]
        D --> E[("ChromaDB<br/>vektör veritabanı")]
    end
    subgraph SORGU["Sorgu (her soruda)"]
        Q["Kullanıcı sorusu"] --> R["retriever.py<br/>soruyu vektörle, top-k getir"]
        E --> R
        R --> G["generator.py<br/>prompt + LLM"]
        G --> O["Cevap + kaynaklar<br/>dosya, sayfa, chunk"]
    end
    UI["ui.py (Streamlit)"] --> A
    UI --> Q
    O --> UI
```

## 3. Modüller ve sorumlulukları

| Modül | Girdi | Çıktı | Durum |
|---|---|---|---|
| `document_loader.py` | Dosya yolu | `{content, metadata}` listesi (sayfa bazlı) | ✅ Yazıldı |
| `chunker.py` | Sayfa listesi | Chunk listesi (+ chunk no, kaynak) | ⏳ Sıradaki (8-9. gün) |
| `embedder.py` | Chunk metinleri | Vektörler | Hafta 3 |
| `retriever.py` | Soru | Top-k chunk + skor | Hafta 3 |
| `generator.py` | Soru + chunk'lar | Kaynaklı cevap | Hafta 4 |
| `ui.py` | Kullanıcı etkileşimi | Web arayüzü | Hafta 5 |

## 4. Veri akışında taşınan "künye" (metadata)

Her chunk, kaynağını gösterebilmek için şu bilgiyi taşır:

```python
{
    "content": "Yıllık izin 14 iş günüdür...",
    "metadata": {
        "source": "ornek_sirket_politikasi.txt",   # dosya adı
        "page": 1,                                  # sayfa
        "chunk_id": 3,                              # chunk sırası (chunker ekler)
        "file_type": "txt"
    }
}
```
