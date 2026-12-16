# Hafta 2 İlerleme Raporu

**Öğrenci:** Cihan Yetgin<br/>
**Staj haftası:** 2 (plandaki 3. ve 4. günler)<br/>
**Tarih:** {{TARIH}}<br/>
**Proje:** PDF / Word dokümanları için kaynak gösterimli RAG tabanlı soru-cevap sistemi<br/>
**Kod deposu:** https://github.com/cihanyetgin/RAG_Staj_Projesi

## 1. Bu hafta ne yaptım?

Bu hafta projede kullanacağım araçları karşılaştırıp seçtim. Sonra bilgisayarıma geliştirme ortamını kurdum. Projeyi Git ile takip etmeye başladım ve GitHub'a yükledim.

| Gün | Yaptığım iş | Çıktı |
|---|---|---|
| 3 | LangChain, LlamaIndex, ChromaDB, FAISS, Streamlit gibi araçları karşılaştırdım | Araç tablosu (bölüm 2) |
| 4 | Python sanal ortamı, kütüphaneler, Git deposu, klasör yapısı | `requirements.txt`, ilk Git commit'i |

## 2. Araç karşılaştırması (3. gün)

Her bileşen için seçenekleri karşılaştırdım ve neden seçtiğimi yazdım.

| Bileşen | Seçenekler | Seçtiğim | Neden? |
|---|---|---|---|
| Dil | Python | **Python** | RAG araçlarının hepsi Python'da. Stajın planında da önerilmiş. |
| PDF okuma | PyMuPDF, pdfplumber | **PyMuPDF** | Hızlı. Sayfa sayfa okuması ve sayfa numarasını vermesi kolay. pdfplumber tablolarda iyi ama daha yavaş. |
| Word okuma | python-docx | **python-docx** | `.docx` dosyaları için standart kütüphane. |
| RAG çatısı | LangChain, LlamaIndex | **LangChain** | Kullanan çok kişi var, öğrenmek için çok örnek ve anlatım var. LlamaIndex de uygun ama LangChain'i öğrenmek benim için daha kolay. |
| Vektör veritabanı | ChromaDB, FAISS | **ChromaDB** | Kurması kolay. Veriyi diske kaydediyor ve parçanın bilgilerini (metadata) de saklıyor. FAISS çok hızlı ama bunlar için ekstra kod gerekiyor. |
| Arayüz | Streamlit, FastAPI | **Streamlit** | Az kodla hızlı bir arayüz yapılıyor. Demo için yeterli. |
| Kod yönetimi | Git, GitHub | **Git + GitHub** | Planda istenmiş. Hoca kodu GitHub'dan görebilir. |
| Embedding modeli | Çok dilli modeller | **Karar verilmedi** | Plandaki 11. günde Türkçe örneklerle deneyip seçeceğim. |
| Dil modeli (LLM) | API veya yerel model | **Karar verilmedi** | Plandaki 17. günde maliyet, hız ve Türkçe kalitesine bakıp seçeceğim. |

Embedding modelini ve dil modelini bilerek erteledim. Şimdi tahminle seçmek yerine, deneyip sonuçlara bakarak seçmenin daha doğru olacağını düşündüm.

## 3. Geliştirme ortamı (4. gün)

**Python ve sanal ortam.** Python 3.13 kullandım. Projeye özel bir sanal ortam (`.venv`) kurdum. Böylece projenin kütüphaneleri bilgisayarımdaki diğer projelerle karışmıyor.

**Kütüphaneler.** Kütüphanelerin isimlerini `requirements.txt` dosyasına yazdım. Başkası bu dosya ile aynı ortamı kurabilir.

| Kütüphane | Ne işe yarıyor? |
|---|---|
| `langchain` (ve yan paketleri) | RAG adımlarını birbirine bağlayan çatı |
| `chromadb` | Vektör veritabanı |
| `pymupdf` | PDF okuma |
| `python-docx` | Word okuma |
| `streamlit` | Web arayüzü |
| `python-dotenv` | API anahtarlarını güvenli saklamak için |
| `tiktoken` | Metindeki token sayısını ölçmek için |

Bu kütüphaneler kendi bağımlılıklarıyla birlikte yaklaşık 100 paket kuruyor.

[[EKRAN: hafta2_sanal_ortam.png | Terminalde sanal ortam açıkken ana kütüphanelerin "pip list" çıktısı]]

**Git ve GitHub.** Git'i kurdum ve projeyi takibe aldım. `.gitignore` dosyası ile sanal ortam gibi büyük ve gereksiz dosyaları dışarıda bıraktım. GitHub'da `RAG_Staj_Projesi` adlı bir depo açtım ve ilk commit'i gönderdim.

[[EKRAN: hafta2_github_ilk_commit.jpg | GitHub deposunun ilk commit sonrası görünümü]]

**Klasör yapısı.**

```
RAG_Staj_Projesi/
├── src/            Kaynak kodlar
├── data/           Örnek dokümanlar
├── tests/          Testler
├── docs/           Raporlar ve belgeler
├── requirements.txt
├── README.md
└── .gitignore
```

## 4. Karşılaştığım sorunlar ve çözümler

| Sorun | Çözüm |
|---|---|
| Git'i kurduktan sonra terminal `git` komutunu tanımadı | Terminal, açıldığı anda yüklü programları öğreniyor. Terminali kapatıp yeniden açınca sorun çözüldü. |
| Git yükleyicisi yönetici izni istedi | Yükleyiciyi kendim çalıştırıp kurdum. |
| `git push` komutunda "not a git repository" hatası | Terminal proje klasöründe değildi. `cd` komutu ile proje klasörüne geçtim. |
| GitHub'a ilk gönderimde giriş istendi | Açılan pencerede tarayıcıdan hesabıma giriş yapıp izin verdim. |

## 5. Gelecek hafta

- Sistemin mimari diyagramını çizmek ve modülleri belirlemek (document_loader, chunker, embedder, retriever, generator, ui).
- Örnek PDF, Word ve TXT dokümanları hazırlamak.
- Bu dokümanlardan metin çıkaran ilk kodu yazmak.
