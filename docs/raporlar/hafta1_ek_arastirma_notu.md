# Hafta 1 - Ek: Araştırma Notu (Taslak)

**Öğrenci:** Cihan Yetgin<br/>
**Tarih:** {{TARIH}}<br/>
**Konu:** RAG ve temel kavramlar

## 1. Neden RAG'e ihtiyaç var?

Büyük dil modelleri (LLM) internetten ve kitaplardan öğrendikleri bilgilerle eğitilir. Bu yüzden iki sorunları var:

1. **Özel dokümanlarımızı bilmezler.** Şirket yönetmeliğini, ders notumuzu ya da iç raporumuzu eğitim sırasında görmemişlerdir.
2. **Emin olmadıklarında uydurabilirler.** Buna *halüsinasyon (hallucination)* denir. Cevap çok inandırıcı görünür ama yanlıştır.

**RAG (Retrieval-Augmented Generation)** bu iki sorunu birlikte çözmeye çalışır. Kelimeler ne demek:

- **Retrieval:** İlgili bilgiyi bulmak (arama).
- **Augmented:** Bulunan bilgiyle desteklemek.
- **Generation:** Cevabı üretmek.

Yani önce dokümanlardan soruyla ilgili parçaları buluruz, sonra modele "sadece bunlara bakarak cevap ver" deriz.

> **Benzetme:** Açık kitap sınavı. Öğrenci her şeyi ezbere bilmek zorunda değil. Kitapta ilgili sayfayı bulur, ona bakarak cevap yazar ve hangi sayfaya baktığını söyler.

## 2. RAG nasıl çalışır?

### Aşama A: Hazırlık (dokümanlar eklenince bir kere yapılır)

1. **Yükleme:** PDF, Word veya TXT dosyasından metin çıkarılır.
2. **Temizleme:** Gereksiz boşluk, sayfa numarası gibi çöpler silinir.
3. **Parçalama (chunking):** Uzun metin küçük parçalara bölünür.
4. **Embedding:** Her parça, anlamını temsil eden bir sayı dizisine çevrilir.
5. **Kaydetme:** Bu sayı dizileri (vektörler), parçanın bilgileriyle birlikte vektör veritabanına yazılır.

### Aşama B: Soru-cevap (her soruda yapılır)

1. Kullanıcının sorusu da aynı yöntemle sayı dizisine çevrilir.
2. Veritabanında soruya en yakın parçalar bulunur (top-k).
3. Bu parçalar ve soru, bir **prompt** içinde dil modeline verilir.
4. Model cevabı yazar. Cevapla birlikte kaynaklar (dosya adı, sayfa) gösterilir.

## 3. Kavramlar

| Kavram | Ne demek? | Projede ne işe yarıyor? |
|---|---|---|
| Token | Modelin metni okuduğu küçük birim (kelime ya da kelime parçası) | Modelin bir seferde alabileceği metin miktarı token ile sınırlı |
| Chunk | Dokümanın küçük bir parçası | Aramanın ve kaynak göstermenin temel birimi |
| Overlap | Art arda gelen iki chunk'ın ortak kısmı | Bir cümle iki chunk arasında bölünürse anlam kaybolmasın diye |
| Embedding | Bir metnin anlamını temsil eden sayı dizisi | Anlamca benzer metinler benzer sayı dizileri alır |
| Vektör veritabanı | Bu sayı dizilerini saklayan ve benzerlik araması yapan veritabanı | Projede ChromaDB kullanacağım |
| Benzerlik skoru | İki sayı dizisinin ne kadar benzediğini gösteren değer | Soruya en yakın chunk'ları sıralamak için |
| Top-k | En benzer k tane sonucu getirmek | Her soru için en az 3 kaynak parça getirilmesi isteniyor |
| Metadata | Chunk'ın bilgileri: dosya adı, sayfa, chunk numarası | Cevapta kaynak gösterebilmek için şart |
| Prompt | Modele verilen talimat, bağlam ve soru | "Sadece verilen kaynaklara göre cevap ver" kuralı burada yazılır |
| Halüsinasyon | Modelin dayanağı olmayan bilgi üretmesi | Önlemeye çalışacağımız ana sorun |

## 4. Chunking neden önemli?

- Chunk çok **büyük** olursa içinde alakasız bilgi de olur, arama isabeti düşer.
- Chunk çok **küçük** olursa cümleler yarıda kalır, anlam kaybolur.
- **Overlap** bırakmak, sınırdaki bilginin kaybolmasını önler.
- Başlangıç için 500-1000 karakter ve %10-20 overlap öneriliyor. Bunu kendi dokümanlarımda deneyip ölçeceğim (plandaki 8. gün).

## 5. Embedding ve arama nasıl çalışıyor? (küçük bir örnek)

Embedding'i anlamak için çok basit bir örnek düşündüm. Gerçek modeller yüzlerce sayıdan oluşan diziler üretir. Ben anlaşılsın diye sadece **2 sayılı** dizi kullandım. **Buradaki sayılar anlatmak için uydurulmuştur**, gerçek bir modelden çıkmadı.

| Cümle | Sayı dizisi |
|---|---|
| "Yıllık izin kaç gündür?" (soru) | [0.9, 0.1] |
| "Çalışanlar yılda 14 gün izin kullanır." | [0.85, 0.15] |
| "Kafeterya menüsü haftalık değişir." | [0.1, 0.9] |

Soru ile izin cümlesinin sayı dizileri birbirine çok yakın. Kafeterya cümlesi ise çok uzak. Sistem soruya en yakın dizilere sahip cümleleri getirir. Bu yüzden "izin" cümlesi bulunur, "kafeterya" cümlesi bulunmaz. Kelimeler birebir aynı olmasa bile anlam benzerliğiyle bulabilmesi, bu yöntemin düz kelime aramasından farkı.

**Top-k:** Soruya en yakın k tane parça getirilir. Örneğin k = 3 ise en yakın 3 parça alınır.

## 6. Prompt nasıl olabilir? (fikir örneği)

Dil modeline verilecek talimatı şöyle düşünüyorum. Bu sadece bir fikir, gerçek hâlini plandaki 16. günde yazıp deneyeceğim.

```
Sana verilen KAYNAKLAR dışında bilgi kullanma.
Cevap kaynaklarda yoksa sadece "Bu bilgi dokümanda bulunamadı." yaz.
Cevabın sonunda kullandığın kaynağı (dosya adı, sayfa) belirt.

KAYNAKLAR:
[1] ornek_sirket_politikasi.txt, sayfa 1: "... yıllık ücretli izin süreleri ..."

SORU: Yıllık izin kaç gündür?
```

## 7. Halüsinasyonu nasıl azaltacağım?

Bunları plandaki 16-19. günlerde uygulayacağım:

1. Prompt'a açık kural yazmak: "Sadece verilen kaynaklara dayan. Cevap yoksa 'bu bilgi dokümanda bulunamadı' de."
2. Benzerlik skoru çok düşükse modele hiç sormamak.
3. Cevapta kaynağı her zaman göstermek.
4. Test setine bilerek dokümanda olmayan sorular koymak.

## 8. Henüz karar vermediğim konular

- **Embedding modeli:** Türkçe'yi iyi anlayan bir model seçmem lazım. Plandaki 11. günde birkaç modeli deneyip karşılaştıracağım.
- **Dil modeli:** İnternetten API ile mi, bilgisayarda yerel mi çalışacak? Plandaki 17. günde karar vereceğim.
