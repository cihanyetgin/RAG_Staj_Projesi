# Hafta 2 İlerleme Raporu

**Öğrenci:** Cihan Yetgin
**Proje:** PDF / Word dokümanları için kaynak gösterimli RAG tabanlı soru-cevap sistemi
**Tarih:** {{TARIH}}
**Kod deposu:** https://github.com/cihanyetgin/RAG_Staj_Projesi

## 1. Bu hafta ne yaptım?

Bu hafta sistemin ilk iki aşamasını yazdım: dokümanı okuyup temizlemek ve metni parçalara bölmek. Her parçanın yanına "bu parça hangi dosyanın kaçıncı sayfasından geldi" bilgisini ekledim. Sonunda bunları tek komutla çalışan bir yapıya getirdim ve 38 otomatik testle kontrol ettim.

| Gün | Yaptığım iş | Çıktı |
|---|---|---|
| 6 | Örnek dokümanlar hazırladım, PDF/Word/TXT okuma denedim | `document_loader.py` |
| 7 | Metin temizleme fonksiyonları yazdım | `text_cleaner.py` |
| 8 | Parçalama (chunking) yöntemlerini yazıp farklı boyutlarla denedim | `chunker.py`, deney sonuçları |
| 9 | Her parçaya kaynak bilgisi (metadata) ekledim | Chunk veri yapısı |
| 10 | Okuma ve parçalamayı tek akışta birleştirdim, test yazdım | `load_and_chunk()`, 38 test |

## 2. Gün 6: Dokümanları okumak

Elimde gerçek bir kurum dokümanı olmadığı için denemek üzere **4 örnek doküman hazırladım**. İçerikleri kurgusal. Dosyalar `data/` klasöründe:

| Dosya | Tür | Sayfa | Kullanılan kütüphane |
|---|---|---|---|
| `ornek_akademik_rapor.pdf` | PDF | 2 | PyMuPDF |
| `ornek_bilgi_kilavuzu.docx` | Word | 1 | python-docx |
| `ornek_sirket_politikasi.txt` | TXT | 1 | (Python'un kendisi) |
| `ornek_kutuphane_yonergesi.txt` | TXT | 1 | (Python'un kendisi) |

`document_loader.py` dosyanın uzantısına bakıp doğru yöntemi kendisi seçiyor. PDF'i **sayfa sayfa** okuyorum, çünkü cevapta "şu sayfadan" diyebilmek için sayfa numarasını baştan saklamam gerekiyor. Word dosyalarında sayfa bilgisi dosyanın içinde tutulmadığı için Word'ün tamamı "sayfa 1" sayılıyor.

```
✓ Yüklendi: ornek_akademik_rapor.pdf (2 sayfa/parça)
✓ Yüklendi: ornek_bilgi_kilavuzu.docx (1 sayfa/parça)
✓ Yüklendi: ornek_kutuphane_yonergesi.txt (1 sayfa/parça)
✓ Yüklendi: ornek_sirket_politikasi.txt (1 sayfa/parça)
Toplam okunan sayfa/bölüm sayısı: 5
```

[[EKRAN: hafta2_loader_cikti.png | "python src/document_loader.py" komutunun çıktısı]]

## 3. Gün 7: Metni temizlemek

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

## 4. Gün 8: Metni parçalara bölmek (chunking)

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

[[EKRAN: hafta2_chunk_deneyi.png | "python scripts/chunk_denemesi.py" komutunun çıktısı]]

### Gözlemlerim

- **200 karakter çok küçük.** Çok fazla parça çıkıyor (35-41). Bir bilginin cümleleri farklı parçalara dağılabilir.
- **1000 karakterde** az parça çıkıyor ama bir parçanın içine birden fazla konu girebiliyor.
- **Sabit uzunlukta bölüm başlığı ortadan kesilebiliyor.** Kütüphane yönergesinde (300 karakter ile) bir parça `KÜTÜPHANE KARTI Üniversitenin kayıtlı...` diye başladı. Yani "2. ÜYELİK VE KÜTÜPHANE KARTI" başlığının yarısı bir önceki parçada kaldı. İlk parçanın bölüm bilgisi de boş kaldı.
- **Paragraf yönteminde** her parça kendi bölüm başlığıyla başlıyor (`2. ÜYELİK VE KÜTÜPHANE KARTI Üniversitenin...`) ve bölüm bilgisi doğru çıkıyor.
- Paragraf yönteminde parçalar daha kısa oluyor (ortalama 285). Bunun sebebi, farklı bölümleri birleştirmemesi.

### Şimdilik seçtiğim ayar

Varsayılan olarak **paragraph, boyut 500, overlap 50** kullanıyorum. Sebebi, bölüm bilgisini doğru verip cümleleri bütün tutması.

Bu seçimi **henüz arama başarısıyla ölçmedim**. Şu an sadece parçaların şekline bakarak karar verdim. 3. haftada gerçek sorularla deneyip gerekirse değiştireceğim.

Not: Paragraf yönteminde overlap sadece 500 karakterden uzun bir paragraf kesilirken kullanılıyor.

## 5. Gün 9: Her parçaya kaynak bilgisi eklemek (metadata)

Sistemin vaadi "cevabı kaynağıyla göstermek". Bunun için her parçanın yanında bir kimlik bilgisi taşıyorum. Örnek bir parça (kütüphane yönergesinin 4. parçası):

```
{
  "content": "4. SÜRE UZATMA VE GECİKME\nÖdünç alınan kitabın süresi, başka bir
              kullanıcı tarafından rezerve edilmemişse en fazla 2 kez uzatılabilir. ...",
  "metadata": {
    "source": "ornek_kutuphane_yonergesi.txt",
    "page": 1,
    "file_type": "txt",
    "chunk_index": 4,
    "chunk_id": "ornek_kutuphane_yonergesi.txt#4",
    "section": "4. SÜRE UZATMA VE GECİKME",
    "char_count": 424
  }
}
```

| Alan | Anlamı |
|---|---|
| `source` | Dosya adı |
| `page` | Sayfa numarası |
| `chunk_index` | O dosyadaki kaçıncı parça olduğu |
| `chunk_id` | Her parçaya özel benzersiz kimlik (veritabanı için gerekli) |
| `section` | Parçanın ait olduğu bölüm başlığı (başlık yoksa boş) |
| `char_count` | Parçanın uzunluğu |

Bölüm başlığını `1. BAŞLIK` veya `Bölüm 1: Başlık` gibi yazılmış satırlardan tespit ediyorum. Boş yerleri `None` yerine boş yazı bıraktım, çünkü 3. haftada kullanacağım ChromaDB `None` değerini kabul etmiyor. Bunu testle de kontrol ettim.

## 6. Gün 10: Tek akış ve testler

Okuma, temizleme, parçalama ve metadata ekleme işlerini tek fonksiyonda birleştirdim: `load_and_chunk()`. Bir klasör veriyorum, kaynak bilgili parçalar geri geliyor. 3. haftada embedding adımı doğrudan bunun çıktısını alacak.

`python src/main.py` çıktısı:

```
Toplam 20 chunk üretildi:

  ornek_akademik_rapor.pdf: 4 chunk
  ornek_bilgi_kilavuzu.docx: 3 chunk
  ornek_kutuphane_yonergesi.txt: 9 chunk
  ornek_sirket_politikasi.txt: 4 chunk
```

### Testler

Kodun doğru çalıştığından emin olmak için **38 otomatik test** yazdım. Hepsi geçiyor:

```
python -m unittest discover -s tests -v
...
Ran 38 tests in 0.127s
OK
```

[[EKRAN: hafta2_testler.png | Testlerin çalıştırılması ve "OK" sonucu]]

Testlerin kontrol ettikleri:

- Temizleme: fazla boşluk, gizli karakterler, Türkçe harflerin bozulmaması
- Sayfa numarası ve tekrar eden başlık/altbilginin silinmesi (gerçek bir PDF ile)
- Chunk uzunluğunun sınırı aşmaması, kelimenin ortadan bölünmemesi, overlap'in olması, hiçbir metnin kaybolmaması
- Başlık tespiti ve bölümlerin karışmaması
- Metadata alanlarının eksiksiz olması, `chunk_id`'lerin benzersiz olması
- "Yıllık izin 14 iş günüdür" bilgisinin, doğru dosyadaki parçalardan birinde bulunabilmesi

## 7. Karşılaştığım sorunlar ve çözümler

| Sorun | Çözüm |
|---|---|
| Örnek PDF'ten okunan metinde Türkçe harfler bozuk çıktı (`TÜRK·YE`, `Do·al`) | Sorun okuma kodunda değil, PDF'i üretirken kullandığım yazı tipindeydi. Bu yazı tipi ı, ğ, ş harflerini içermiyordu. PDF'i Arial yazı tipi gömerek yeniden ürettim (`scripts/olustur_ornek_pdf.py`). |
| PDF'ten gelen metinde gözle görünmeyen bir karakter vardı | Temizleme fonksiyonuna bu karakteri silen bir adım ekledim. |
| PDF'te başlıklar ayrı satırda ama aralarında boş satır yok. Bu yüzden bütün sayfa tek paragraf gibi görünüyordu | Bir başlık satırı görünce yeni bir paragraf başlatıyorum. Böylece bölümler ayrılabildi. |

## 8. Sınırlılıklar (şu an yapamadıklarım)

- Dokümanlarım kurgusal ve kısa. Başarı ölçütü **en az 5 doküman** istiyor, şu an 4 var. Birini daha eklemem gerekiyor.
- Başlık tespiti sadece `1. Başlık` ve `Bölüm 1: Başlık` biçimlerini tanıyor. Başka biçimde yazılmış başlıkları göremez.
- Taranmış (fotoğraf gibi) PDF'leri okuyamam. Bunlarda yazı yok, resim var. Bunun için OCR gerekir, planın dışında.
- Tekrar eden başlık silmeyi gerçek bir PDF'te değil, kendi ürettiğim PDF'te test ettim.
- Chunk boyutu seçimi henüz arama başarısıyla ölçülmedi.

## 9. Gelecek hafta

- Türkçe'yi iyi anlayan bir embedding modeli seçmek (birkaç modeli deneyerek).
- Parçaları vektöre çevirip ChromaDB'ye kaydetmek.
- Tek komutla çalışan indeksleme akışı yazmak.
- Soruya en yakın parçaları getiren `retriever.py` yazmak.
- En az 15 soru ile arama başarısını test etmek.
