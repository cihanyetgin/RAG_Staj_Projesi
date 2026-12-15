# Hafta 4 İlerleme Raporu (TASLAK)

> **Taslak:** Bu hafta (21-22 Aralık) henüz gelmedi. Çalışmaları önceden yaptığım için taslağı hazırladım. Hafta gelince gözden geçirip son hâlini vereceğim.

**Öğrenci:** Cihan Yetgin<br/>
**Staj haftası:** 4 (plandaki 7. ve 8. günler)<br/>
**Tarih:** {{TARIH}}<br/>
**Proje:** PDF / Word dokümanları için kaynak gösterimli RAG tabanlı soru-cevap sistemi<br/>
**Kod deposu:** https://github.com/cihanyetgin/RAG_Staj_Projesi

## 1. Bu hafta ne yaptım?

Bu hafta okunan metni temizleyen fonksiyonları yazdım. Sonra metni parçalara bölme (chunking) yöntemlerini yazıp farklı boyutlarla denedim.

| Gün | Yaptığım iş | Çıktı |
|---|---|---|
| 7 | Metin temizleme fonksiyonları | `text_cleaner.py` |
| 8 | Parçalama (chunking) yöntemleri ve boyut deneyi | `chunker.py`, deney sonuçları |

## 2. Metni temizlemek (7. gün)

PDF'ten çıkan ham metinde işe yaramayan şeyler olur. Bunlar parçalara karışırsa aramayı bozar. `text_cleaner.py` dosyasında şunları temizliyorum:

- Üst üste gelen boşluklar ve gereksiz boş satırlar
- Gözle görünmeyen bozuk karakterler (PDF'lerde satır sonu tirelemesinden kalan gizli karakterler)
- Sayfa numarası satırları (`3`, `Sayfa 4`, `2 / 10`, `- 5 -`)
- Her sayfada tekrar eden başlık ve altbilgiler

Örnek:

| Önce | Sonra |
|---|---|
| `"  Merhaba    dünya \n\n\n\n  nasılsın?  "` | `"Merhaba dünya\n\nnasılsın?"` |

Tekrar eden başlık/altbilgi silme şöyle çalışıyor: Her sayfanın ilk ve son 3 satırına bakıyorum. Bir satır sayfaların çoğunda tekrar ediyorsa (en az 3 sayfada) başlık ya da altbilgi sayıyorum ve siliyorum. Sayfanın ortasındaki metne dokunmuyorum. "Sayfa 1", "Sayfa 2" gibi sadece rakamı değişen satırlar da aynı sayılıyor.

Bunu **4 sayfalık gerçek bir PDF** üreterek test ettim. PDF'in her sayfasına başlık ve "Sayfa N" yazdım. Yükleyiciden geçince bunlar silindi, sayfa numaraları (1-4) doğru kaldı.

## 3. Metni parçalara bölmek (8. gün)

Bir sayfa binlerce karakter olabilir. Ama sorunun cevabı genelde sadece bir iki cümledir. Metni küçük parçalara bölersem arama daha isabetli olur ve cevabın hangi bölümden geldiğini gösterebilirim.

İki yöntem yazdım:

**1) Sabit uzunluk (`fixed`):** Metni belli uzunlukta keser. Kelimeyi ortadan bölmez, en yakın boşlukta keser. Parçalar birbirine **overlap** (örtüşme) kadar girer. Yani bir parçanın son kısmı sonraki parçanın başında da vardır. Bunun sebebi, kesme noktasına denk gelen bir cümlenin anlamının kaybolmaması.

**2) Paragraf / bölüm bazlı (`paragraph`):** Başlıklara ve paragraflara göre böler. Aynı bölümdeki küçük paragrafları birleştirir. Çok uzun paragrafı sabit uzunlukla keser. Farklı bölümler asla aynı parçada birleşmez.

### Deney: farklı boyutları denedim

4 dokümanın tamamı (5 sayfa, 5651 karakter) ile 6 farklı ayar denedim:

| Yöntem | Boyut | Overlap | Chunk sayısı | Ortalama uzunluk | En kısa | En uzun |
|---|---|---|---|---|---|---|
| fixed | 200 | 20 | 35 | 174 | 23 | 199 |
| fixed | 500 | 50 | 14 | 433 | 126 | 498 |
| fixed | 1000 | 100 | 8 | 742 | 270 | 999 |
| paragraph | 200 | 20 | 41 | 144 | 29 | 198 |
| paragraph | 500 | 50 | 20 | 285 | 58 | 498 |
| paragraph | 1000 | 100 | 16 | 352 | 148 | 598 |

[[EKRAN: hafta4_chunk_deneyi.png | "python scripts/chunk_denemesi.py" komutunun çıktısı]]

### Gözlemlerim

- **200 karakter çok küçük.** Çok fazla parça çıkıyor (35-41). Bir bilginin cümleleri farklı parçalara dağılabilir.
- **1000 karakterde** az parça çıkıyor ama bir parçanın içine birden fazla konu girebiliyor.
- **Sabit uzunlukta bölüm başlığı ortadan kesilebiliyor.** Kütüphane yönergesinde (300 karakter ile) bir parça `KÜTÜPHANE KARTI Üniversitenin kayıtlı...` diye başladı. Yani "2. ÜYELİK VE KÜTÜPHANE KARTI" başlığının yarısı bir önceki parçada kaldı. İlk parçanın bölüm bilgisi de boş kaldı.
- **Paragraf yönteminde** her parça kendi bölüm başlığıyla başlıyor (`2. ÜYELİK VE KÜTÜPHANE KARTI Üniversitenin...`) ve bölüm bilgisi doğru çıkıyor.
- Paragraf yönteminde parçalar daha kısa oluyor (ortalama 285). Bunun sebebi, farklı bölümleri birleştirmemesi.

### Şimdilik seçtiğim ayar

Varsayılan olarak **paragraph, boyut 500, overlap 50** kullanıyorum. Sebebi, bölüm bilgisini doğru verip cümleleri bütün tutması.

Bu seçimi **henüz arama başarısıyla ölçmedim**. Şu an sadece parçaların şekline bakarak karar verdim. Arama (retrieval) testlerine geçince gerçek sorularla deneyip gerekirse değiştireceğim.

Not: Paragraf yönteminde overlap sadece 500 karakterden uzun bir paragraf kesilirken kullanılıyor.

## 4. Karşılaştığım sorunlar ve çözümler

| Sorun | Çözüm |
|---|---|
| PDF'ten gelen metinde gözle görünmeyen bir karakter vardı | Temizleme fonksiyonuna bu karakteri silen bir adım ekledim. |
| PDF'te başlıklar ayrı satırda ama aralarında boş satır yok. Bu yüzden bütün sayfa tek paragraf gibi görünüyordu | Bir başlık satırı görünce yeni bir paragraf başlatıyorum. Böylece bölümler ayrılabildi. |

## 5. Sınırlılıklar

- Başlık tespiti sadece `1. Başlık` ve `Bölüm 1: Başlık` biçimlerini tanıyor. Başka biçimde yazılmış başlıkları göremez.
- Tekrar eden başlık silmeyi gerçek bir PDF'te değil, kendi ürettiğim PDF'te test ettim.
- Chunk boyutu seçimi henüz arama başarısıyla ölçülmedi.

## 6. Gelecek hafta

- Her parçaya kaynak bilgisi (dosya adı, sayfa numarası, parça numarası, bölüm) eklemek.
- Okuma ve parçalamayı tek akışta birleştirmek ve testler yazmak.
