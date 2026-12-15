# Hafta 5 İlerleme Raporu (TASLAK)

> **Taslak:** Bu hafta (28-29 Aralık) henüz gelmedi. Çalışmaları önceden yaptığım için taslağı hazırladım. Hafta gelince gözden geçirip son hâlini vereceğim.

**Öğrenci:** Cihan Yetgin<br/>
**Staj haftası:** 5 (plandaki 9. ve 10. günler)<br/>
**Tarih:** {{TARIH}}<br/>
**Proje:** PDF / Word dokümanları için kaynak gösterimli RAG tabanlı soru-cevap sistemi<br/>
**Kod deposu:** https://github.com/cihanyetgin/RAG_Staj_Projesi

## 1. Bu hafta ne yaptım?

Bu hafta her parçaya kaynak bilgisini (metadata) ekledim. Sonra okuma, temizleme ve parçalamayı tek akışta birleştirdim ve 38 otomatik testle kontrol ettim.

| Gün | Yaptığım iş | Çıktı |
|---|---|---|
| 9 | Her parçaya kaynak bilgisi (metadata) ekledim | Parça veri yapısı |
| 10 | Okuma ve parçalamayı tek akışta birleştirdim, test yazdım | `load_and_chunk()`, 38 test |

## 2. Her parçaya kaynak bilgisi eklemek (9. gün)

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

Bölüm başlığını `1. BAŞLIK` veya `Bölüm 1: Başlık` gibi yazılmış satırlardan tespit ediyorum. Boş yerleri `None` yerine boş yazı bıraktım, çünkü ileride kullanacağım ChromaDB `None` değerini kabul etmiyor. Bunu testle de kontrol ettim.

## 3. Tek akış ve testler (10. gün)

Okuma, temizleme, parçalama ve metadata ekleme işlerini tek fonksiyonda birleştirdim: `load_and_chunk()`. Bir klasör veriyorum, kaynak bilgili parçalar geri geliyor. Sonraki aşamada embedding adımı doğrudan bunun çıktısını alacak.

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

[[EKRAN: hafta5_testler.png | Testlerin çalıştırılması ve "OK" sonucu]]

Testlerin kontrol ettikleri:

- Temizleme: fazla boşluk, gizli karakterler, Türkçe harflerin bozulmaması
- Sayfa numarası ve tekrar eden başlık/altbilginin silinmesi (gerçek bir PDF ile)
- Chunk uzunluğunun sınırı aşmaması, kelimenin ortadan bölünmemesi, overlap'in olması, hiçbir metnin kaybolmaması
- Başlık tespiti ve bölümlerin karışmaması
- Metadata alanlarının eksiksiz olması, `chunk_id`'lerin benzersiz olması
- "Yıllık izin 14 iş günüdür" bilgisinin, doğru dosyadaki parçalardan birinde bulunabilmesi

## 4. Karşılaştığım sorunlar ve çözümler

Bu hafta kayda değer bir sorunla karşılaşmadım.

## 5. Sınırlılıklar

- Dokümanlarım kurgusal ve kısa. Başarı ölçütü **en az 5 doküman** istiyor, şu an 4 var. Birini daha eklemem gerekiyor.
- Taranmış (fotoğraf gibi) PDF'leri okuyamam. Bunun için OCR gerekir, planın dışında.
- Word dosyalarında sayfa numarası alamıyorum.

## 6. Gelecek hafta

- Türkçe'yi iyi anlayan bir embedding modeli seçmek (birkaç modeli deneyerek).
- Parçaları vektöre çevirip ChromaDB'ye kaydetmek.
