# Hafta 1 — Araştırma Notu: RAG Kavramları

> Staj planı 1. ve 2. gün çıktısı. Kavramlar önce günlük hayat benzetmesiyle, sonra teknik olarak anlatılmıştır.

## 1. Problem: LLM'ler neden tek başına yetmez?

Büyük Dil Modelleri (LLM) internetten ve kitaplardan öğrendikleri bilgiyle eğitilir. İki temel sınırları vardır:

1. **Kurumun özel dokümanlarını bilmezler.** Şirket yönetmeliğini, ders notunu veya iç raporu eğitim sırasında görmemişlerdir.
2. **Emin olmadıklarında uydurabilirler.** Buna *hallucination* (halüsinasyon) denir.

**RAG (Retrieval-Augmented Generation)** bu iki problemi birlikte çözer: modele cevap vermeden önce *kendi dokümanlarımızdan ilgili parçaları bulup* veririz ve "yalnızca bunlara dayanarak cevap ver" deriz.

> **Benzetme:** Açık kitap sınavı. Öğrenci (LLM) her şeyi ezbere bilmek zorunda değil; önce kitapta (dokümanlarda) ilgili sayfayı bulur, sonra o sayfaya bakarak cevap yazar ve hangi sayfadan baktığını belirtir.

## 2. RAG'in iki aşaması

### A) İndeksleme (bir kere yapılır, çevrimdışı)
1. **Yükleme (Loading):** PDF/Word/TXT'den metin çıkarılır.
2. **Temizleme (Cleaning):** Gereksiz boşluk, bozuk karakter vb. düzeltilir.
3. **Parçalama (Chunking):** Uzun metin küçük parçalara bölünür.
4. **Embedding:** Her parça sayı dizisine (vektöre) çevrilir.
5. **Depolama:** Vektörler + metadata vektör veritabanına yazılır.

### B) Sorgu (her soruda yapılır, çevrimiçi)
1. Kullanıcının sorusu da aynı embedding modeliyle vektöre çevrilir.
2. Veritabanında soruya **en yakın k parça** bulunur (*top-k retrieval*).
3. Bu parçalar + soru bir **prompt** içinde LLM'e verilir.
4. LLM cevabı üretir; cevapla birlikte **kaynaklar** (dosya, sayfa) gösterilir.

## 3. Kavramlar sözlüğü

| Kavram | Tanım | Bu projedeki rolü |
|---|---|---|
| **Token** | Modelin metni işlediği küçük birim (kelime parçası). | Chunk boyutu ve LLM limiti token/karakter ile ölçülür. |
| **Chunk** | Dokümanın küçük bir parçası. | Aramanın ve kaynak göstermenin temel birimi. |
| **Overlap** | Ardışık chunk'ların ortak kısmı. | Bir cümlenin iki chunk arasında bölünüp anlam kaybetmesini önler. |
| **Embedding** | Metnin anlamını temsil eden sayı vektörü. | "İzin süresi" ile "tatil günleri" yakın vektörler üretir. |
| **Vektör veritabanı** | Vektörleri saklayıp benzerlik araması yapan DB. | ChromaDB kullanılacak. |
| **Benzerlik (cosine)** | İki vektörün yön yakınlığı. | Soru–chunk eşleştirmesinde skor olarak kullanılır. |
| **Top-k** | En benzer k sonucu getirme. | Başarı ölçütü: en az 3 kaynak parça. |
| **Metadata** | Chunk hakkında ek bilgi (dosya, sayfa, chunk no). | Kaynak gösterimi için şart. |
| **Prompt** | LLM'e verilen talimat + bağlam + soru. | "Yalnızca kaynaklara göre cevap ver" kuralı burada. |
| **Hallucination** | Modelin dayanaksız bilgi üretmesi. | Hedef: dokümanda yoksa "bulunamadı" demek. |

## 4. Chunking neden kritik?

- Çok **büyük** chunk: içinde alakasız bilgi çoktur, arama keskinliği düşer, LLM'e fazla bağlam gider.
- Çok **küçük** chunk: cümleler yarıda kalır, anlam kaybolur.
- **Overlap**: sınırdaki bilginin kaybolmasını önler.
- Başlangıç noktası (Hafta 2'de deneyip ölçeceğiz): ~500–1000 karakter, %10–20 overlap.

## 5. Hallucination'ı azaltma yöntemleri (Hafta 4'te uygulanacak)

1. Prompt'ta açık kural: "Yalnızca verilen kaynaklara dayan; yoksa 'bu bilgi dokümanda bulunamadı' de."
2. Benzerlik skoru eşiği: Getirilen parçaların skoru çok düşükse LLM'i hiç çağırma.
3. Zorunlu kaynak gösterimi: Cevap kaynak içermiyorsa şüpheli say.
4. Test setine bilerek dokümanda olmayan sorular koymak.

## 6. Açık sorular (ilerleyen günlerde netleşecek)

- Türkçe için hangi embedding modeli? (Hafta 3, 11. gün: birkaç aday denenip seçilecek.)
- LLM yerel mi API mi? (Hafta 4, 17. gün.)
