# 📄 RAG Tabanlı Doküman Soru-Cevap Sistemi

PDF, Word ve TXT dokümanlarına soru sorabilen ve cevabın kaynağını gösteren akıllı bir soru-cevap sistemi.

## 🎯 Proje Amacı

Retrieval-Augmented Generation (RAG) mimarisini kullanarak kurumsal veya akademik dokümanlar üzerinde çalışan, **kaynak gösterimli** bir soru-cevap sistemi geliştirmek.

## 🏗️ Mimari

```
Doküman Yükle → Parçalara Ayır → Vektöre Çevir → İlgili Parçayı Bul → Cevap Üret
```

## 🛠️ Kullanılan Teknolojiler

| Bileşen | Teknoloji |
|---------|-----------|
| Programlama Dili | Python |
| RAG Framework | LangChain |
| Vektör Veritabanı | ChromaDB |
| Embedding Modeli | (belirlenecek) |
| Arayüz | Streamlit |
| Doküman Okuma | PyMuPDF, python-docx |

## 📁 Proje Yapısı

```
RAG_Staj_Projesi/
├── src/                    # Kaynak kodlar
│   ├── main.py             # Ana çalıştırma dosyası
│   ├── document_loader.py  # Doküman yükleme
│   ├── chunker.py          # Metin parçalama
│   ├── embedder.py         # Vektöre çevirme
│   ├── retriever.py        # İlgili parçaları getirme
│   ├── generator.py        # Cevap üretme
│   └── ui.py               # Kullanıcı arayüzü
├── data/                   # Örnek dokümanlar
├── tests/                  # Test dosyaları
├── docs/                   # Dokümantasyon
├── requirements.txt        # Kütüphane listesi
└── README.md               # Bu dosya
```

## 🚀 Kurulum

```bash
# 1. Repoyu klonla
git clone https://github.com/KULLANICI_ADI/RAG_Staj_Projesi.git
cd RAG_Staj_Projesi

# 2. Sanal ortamı oluştur ve aktifleştir
python -m venv .venv
.venv\Scripts\Activate.ps1

# 3. Kütüphaneleri yükle
pip install -r requirements.txt

# 4. Uygulamayı çalıştır
streamlit run src/ui.py
```

## 📝 Lisans

Bu proje staj çalışması kapsamında geliştirilmiştir.
