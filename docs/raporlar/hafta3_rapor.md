# Hafta 3 İlerleme Raporu

**Öğrenci:** Cihan Yetgin<br/>
**Staj haftası:** 3 (plandaki 5. ve 6. günler)<br/>
**Tarih:** {{TARIH}}<br/>
**Proje:** PDF / Word dokümanları için kaynak gösterimli RAG tabanlı soru-cevap sistemi<br/>
**Kod deposu:** https://github.com/cihanyetgin/RAG_Staj_Projesi

## 1. Bu hafta ne yaptım?

Bu hafta önce sistemin mimarisini çizip modülleri belirledim. Sonra ilk gerçek kodu yazdım: PDF, Word ve TXT dosyalarından metin çıkaran `document_loader.py`.

| Gün | Yaptığım iş | Çıktı |
|---|---|---|
| 5 | Mimariyi çizdim, modülleri belirledim | Mimari diyagramı ve modül tablosu (bölüm 2) |
| 6 | Örnek dokümanlar hazırladım, okuma kütüphanelerini denedim | `document_loader.py`, örnek çıktı (bölüm 3) |

## 2. Mimari ve modüller (5. gün)

Sistemi ayrı ayrı Python dosyalarına (modül) böldüm. Böylece her parçayı ayrı yazıp ayrı test edebileceğim. Yeşil kutu yazılmış, gri kutular sonraki günlerde yazılacak modülleri gösteriyor.

[[RESIM: mimari_diyagrami_hafta3.png | Sistemin genel mimarisi]]

| Modül | Aldığı | Verdiği |
|---|---|---|
| `document_loader.py` | Dosya yolu | Sayfa sayfa metin ve kaynak bilgisi |
| `chunker.py` | Sayfalar | Küçük metin parçaları |
| `embedder.py` | Metin parçaları | Vektörler (sayı dizileri) |
| `retriever.py` | Soru | Soruya en yakın parçalar |
| `generator.py` | Soru ve parçalar | Kaynaklı cevap |
| `ui.py` | Kullanıcının işlemleri | Web arayüzü |

## 3. Dokümanları okumak (6. gün)

Elimde gerçek bir kurum dokümanı olmadığı için denemek üzere **4 örnek doküman hazırladım**. İçerikleri kurgusal. Dosyalar `data/` klasöründe:

| Dosya | Tür | Sayfa | Kullandığım yöntem |
|---|---|---|---|
| `ornek_akademik_rapor.pdf` | PDF | 2 | PyMuPDF |
| `ornek_bilgi_kilavuzu.docx` | Word | 1 | python-docx |
| `ornek_sirket_politikasi.txt` | TXT | 1 | Python'un kendi dosya okuması |
| `ornek_kutuphane_yonergesi.txt` | TXT | 1 | Python'un kendi dosya okuması |

`document_loader.py` dosyanın uzantısına bakıp doğru yöntemi kendisi seçiyor. Üç farklı türden metin çıkarıldı:

```
✓ Yüklendi: ornek_akademik_rapor.pdf (2 sayfa/parça)
✓ Yüklendi: ornek_bilgi_kilavuzu.docx (1 sayfa/parça)
✓ Yüklendi: ornek_kutuphane_yonergesi.txt (1 sayfa/parça)
✓ Yüklendi: ornek_sirket_politikasi.txt (1 sayfa/parça)

Toplam okunan sayfa/bölüm sayısı: 5
```

[[EKRAN: hafta3_loader_cikti.png | "python src/document_loader.py" komutunun çıktısı]]

### Nasıl çalışıyor?

- **PDF'i sayfa sayfa okuyorum.** Çünkü cevapta "şu sayfadan" diyebilmek için sayfa numarasını baştan saklamam gerekiyor.
- **Word'de** sayfa bilgisi dosyanın içinde tutulmadığı için tüm dosya "sayfa 1" sayılıyor.
- **TXT'de** önce UTF-8, olmazsa Türkçe Windows kodlaması (cp1254) deniyorum. Böylece eski dosyalarda da Türkçe harfler bozulmuyor.
- Her sayfanın yanında kaynağını gösteren bilgi saklanıyor:

```
{
  "content": "...sayfanın metni...",
  "metadata": {
    "source": "ornek_akademik_rapor.pdf",
    "page": 2,
    "file_type": "pdf"
  }
}
```

### Kütüphane denemesi

PDF için PyMuPDF'i ve Word için python-docx'i denedim, ikisi de işimi gördü. Planda adı geçen pdfplumber'ı **denemedim**, çünkü PyMuPDF ihtiyacımı karşıladı. Tablolu bir PDF ile karşılaşırsam ona bakacağım.

## 4. Karşılaştığım sorunlar ve çözümler

| Sorun | Çözüm |
|---|---|
| Örnek PDF'ten okunan metinde Türkçe harfler bozuk çıktı (`TÜRK·YE`, `Do·al`) | Sorun okuma kodunda değil, PDF'i üretirken kullandığım yazı tipindeydi. O yazı tipi ı, ğ, ş harflerini içermiyordu. PDF'i Arial yazı tipini gömerek yeniden ürettim (`scripts/olustur_ornek_pdf.py`). Bu yüzden Türkçe harfler artık doğru okunuyor. |

## 5. Sınırlılıklar

- Dokümanlarım kurgusal ve kısa. İlerideki başarı ölçütü **en az 5 doküman** istiyor, şu an 4 var. Birini daha eklemem gerekecek.
- **Taranmış** (fotoğraf gibi) PDF'leri okuyamam. Onlarda yazı yok, resim var. Bunun için OCR gerekir, planın dışında.
- Word dosyalarında sayfa numarası alamıyorum.

## 6. Gelecek hafta

- Metin temizleme fonksiyonlarını yazmak: gereksiz boşluk, sayfa numarası, her sayfada tekrar eden başlık ve altbilgi.
- Metni parçalara bölme (chunking) yöntemlerini denemek: sabit uzunluk, örtüşme (overlap), paragraf bazlı.
