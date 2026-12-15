# Hafta 1 İlerleme Raporu

**Öğrenci:** Cihan Yetgin
**Proje:** PDF / Word dokümanları için kaynak gösterimli RAG tabanlı soru-cevap sistemi
**Tarih:** {{TARIH}}
**Kod deposu:** https://github.com/cihanyetgin/RAG_Staj_Projesi

## 1. Bu hafta ne yaptım?

Bu hafta önce RAG sisteminin ne olduğunu ve nasıl çalıştığını öğrendim. Sonra projede kullanacağım araçları seçtim. Bilgisayarıma Python geliştirme ortamını kurdum. Projeyi Git ile takip etmeye başladım ve GitHub'a yükledim. Son olarak sistemin mimari çizimini hazırladım.

| Gün | Yaptığım iş | Çıktı |
|---|---|---|
| 1 | RAG mimarisini inceledim | Kısa mimari özeti (bölüm 2) |
| 2 | Temel kavramları araştırdım | Araştırma notu (Ek 1) |
| 3 | Araçları karşılaştırıp seçtim | Araç tablosu (Ek 2) |
| 4 | Sanal ortam, kütüphaneler, Git, ilk commit | `requirements.txt`, GitHub deposu |
| 5 | Mimariyi çizdim, modülleri belirledim | Mimari diyagramı (bölüm 5) |

## 2. RAG nedir? (kısa özet)

Büyük dil modelleri (ChatGPT, Gemini gibi) benim şirketimin veya okulumun özel dokümanlarını bilmez. Bilmedikleri bir şeyi sorduğumuzda da bazen uydururlar. Buna **halüsinasyon** denir.

RAG bu sorunu şöyle çözer: modele soruyu sormadan önce, kendi dokümanlarımızdan soruyla ilgili parçaları buluruz. Sonra modele "sadece bu parçalara bakarak cevap ver" deriz. Bunu **açık kitap sınavına** benzetebiliriz. Öğrenci her şeyi ezbere bilmez, kitaptan ilgili yeri bulur ve oradan cevap yazar.

Sistem iki aşamada çalışır:

1. **Hazırlık (bir kere):** Dokümanları oku, temizle, küçük parçalara böl, parçaları sayı dizilerine (vektör) çevirip veritabanına kaydet.
2. **Soru-cevap (her soruda):** Soruyu da vektöre çevir, veritabanında en benzer parçaları bul, bu parçaları modele ver ve cevabı kaynaklarıyla göster.

Kavramların açıklaması Ek 1'de.

## 3. Seçtiğim araçlar

| Ne için | Seçtiğim araç |
|---|---|
| Programlama dili | Python |
| PDF okuma | PyMuPDF |
| Word okuma | python-docx |
| RAG çatısı | LangChain |
| Vektör veritabanı | ChromaDB |
| Arayüz | Streamlit |
| Kod yönetimi | Git ve GitHub |

Embedding modelini ve cevap üretecek dil modelini şimdilik **seçmedim**. Bunları ilgili haftada (3. ve 4. hafta) küçük denemeler yapıp karşılaştırarak seçeceğim. Neden bu araçları seçtiğim Ek 2'de.

## 4. Geliştirme ortamı

- Python 3.13 kullandım.
- Projeye özel bir **sanal ortam** (`.venv`) kurdum. Böylece projenin kütüphaneleri bilgisayarımdaki diğer projelerle karışmıyor.
- Gerekli kütüphaneleri kurdum ve isimlerini `requirements.txt` dosyasına yazdım. Başkası bu dosya ile aynı ortamı kurabilir.
- Git kurdum, projeyi takibe aldım. `.gitignore` dosyası ile sanal ortam gibi büyük ve gereksiz dosyaları dışarıda bıraktım.
- GitHub'da `RAG_Staj_Projesi` adlı bir depo açtım ve ilk commit'i gönderdim.

[[EKRAN: hafta1_github_ilk_commit.jpg | GitHub deposunun ilk commit sonrası görünümü]]

[[EKRAN: hafta1_sanal_ortam.png | Terminalde sanal ortam açıkken "pip list" çıktısı]]

## 5. Sistem mimarisi

Sistemi şu parçalara ayırdım. Her parça ayrı bir Python dosyası olacak (modül). Yeşil olanlar şu ana kadar yazılmış, gri olanlar sonraki haftalarda yazılacak.

[[RESIM: mimari_diyagrami.png | Sistemin genel mimarisi]]

| Modül | Görevi |
|---|---|
| `document_loader.py` | Dosyayı okur, metni ve sayfa bilgisini çıkarır |
| `chunker.py` | Metni küçük parçalara böler |
| `embedder.py` | Parçaları vektöre çevirir |
| `retriever.py` | Soruya en yakın parçaları bulur |
| `generator.py` | Parçalara bakarak cevap üretir |
| `ui.py` | Kullanıcının göreceği arayüz |

## 6. Karşılaştığım sorunlar ve çözümler

| Sorun | Çözüm |
|---|---|
| Git'i kurduktan sonra terminal `git` komutunu tanımadı | Terminal, açıldığı anda yüklü programları öğreniyor. Terminali kapatıp yeniden açınca sorun çözüldü. |
| Git yükleyicisi yönetici izni istedi | Yükleyiciyi kendim çalıştırıp kurdum. |
| `git push` komutunda "not a git repository" hatası | Terminal proje klasöründe değildi. `cd` komutu ile proje klasörüne geçtim. |
| GitHub'a ilk gönderimde giriş istendi | Açılan pencerede tarayıcıdan hesabıma giriş yapıp izin verdim. |

## 7. Gelecek hafta

- Farklı dosya türlerinden (PDF, Word, TXT) metin çıkarmak.
- Metni temizlemek (gereksiz boşluk, sayfa numarası, her sayfada tekrar eden başlık).
- Metni parçalara bölmek ve her parçaya kaynak bilgisi eklemek.
- Bunları tek modül hâline getirip test etmek.
