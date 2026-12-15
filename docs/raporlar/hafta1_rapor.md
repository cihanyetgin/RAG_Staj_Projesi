# Hafta 1 İlerleme Raporu

**Öğrenci:** Cihan Yetgin<br/>
**Staj haftası:** 1 (plandaki 1. ve 2. günler)<br/>
**Tarih:** {{TARIH}}<br/>
**Proje:** PDF / Word dokümanları için kaynak gösterimli RAG tabanlı soru-cevap sistemi

## 1. Bu hafta ne yaptım?

Stajın ilk haftasında projenin konusunu ve RAG sisteminin nasıl çalıştığını öğrendim. Bu hafta kod yazmadım. Önce sistemin genel yapısını anladım, sonra temel kavramları araştırıp bir araştırma notu hazırladım.

| Gün | Yaptığım iş | Çıktı |
|---|---|---|
| 1 | RAG sisteminin genel mimarisini inceledim | Kısa mimari özeti ve kavram listesi (bölüm 2 ve 3) |
| 2 | Embedding, chunking, vektör veritabanı, top-k, prompt ve halüsinasyon kavramlarını araştırdım | Araştırma notu (Ek) |

## 2. RAG nedir? (kısa mimari özeti)

Büyük dil modelleri (ChatGPT, Gemini gibi) benim şirketimin veya okulumun özel dokümanlarını bilmez. Bilmedikleri bir şeyi sorduğumuzda da bazen uydururlar. Buna **halüsinasyon** denir.

RAG bu sorunu şöyle çözer: modele soruyu sormadan önce, kendi dokümanlarımızdan soruyla ilgili parçaları buluruz. Sonra modele "sadece bu parçalara bakarak cevap ver" deriz. Bunu **açık kitap sınavına** benzetebiliriz. Öğrenci her şeyi ezbere bilmez, kitaptan ilgili yeri bulur ve oradan cevap yazar.

Sistem iki aşamada çalışır:

**Hazırlık (dokümanlar eklenince bir kere yapılır)**

1. Dokümanı oku (PDF, Word, TXT).
2. Metni temizle.
3. Metni küçük parçalara böl (chunk).
4. Her parçayı anlamını temsil eden bir sayı dizisine (vektör) çevir (embedding).
5. Bu sayı dizilerini vektör veritabanına kaydet.

**Soru-cevap (her soruda yapılır)**

1. Kullanıcının sorusunu da sayı dizisine çevir.
2. Veritabanında soruya en yakın parçaları bul.
3. Bu parçaları ve soruyu dil modeline ver.
4. Modelin cevabını, kullandığı kaynaklarla (dosya adı, sayfa) birlikte göster.

## 3. Öğrenilecek kavramlar listesi

- **Embedding:** Metnin anlamını temsil eden sayı dizisi
- **Chunk ve overlap:** Metin parçası ve parçalar arasındaki örtüşme
- **Vektör veritabanı:** Sayı dizilerini saklayan ve benzerlik araması yapan veritabanı
- **Top-k:** Soruya en yakın k tane sonucu getirmek
- **Metadata:** Parçanın dosya adı, sayfa gibi bilgileri
- **Prompt:** Dil modeline verilen talimat
- **Halüsinasyon:** Modelin dayanağı olmayan bilgi üretmesi

Bu kavramların her birini Ek'teki araştırma notunda açıkladım.

## 4. Araştırmadan çıkardıklarım

- RAG'in asıl faydası, modelin **kendi dokümanlarımızdan** ve **kaynak göstererek** cevap verebilmesi.
- Parçalama (chunking) çok önemli. Parçalar çok büyük olursa arama isabeti düşer, çok küçük olursa cümleler yarım kalır.
- Halüsinasyonu azaltmanın yolları: modele "sadece kaynaklara dayan" demek, benzerlik skoru düşükse modele hiç sormamak ve her cevapta kaynak göstermek.
- Henüz karar vermediğim iki konu var: hangi **embedding modelini** kullanacağım ve dil modelinin **API ile mi yoksa yerel mi** çalışacağı. Bunları ilgili günler gelince (plandaki 11. ve 17. günler) deneyerek seçeceğim.

## 5. Karşılaştığım sorunlar

Bu hafta teorik çalışma yaptığım için teknik bir sorunla karşılaşmadım.

## 6. Gelecek hafta

- Kullanacağım araçları karşılaştırıp seçmek (LangChain, ChromaDB, Streamlit gibi).
- Python sanal ortamını ve gerekli kütüphaneleri kurmak.
- Git ve GitHub'ı kurup projeyi takibe almak, ilk commit'i atmak.

## 7. Not

Staj 30 Kasım'da başladı. Proje ortamını ve ilk kodları staj başlamadan önce hazırlık olarak yaptığım için GitHub'da 23 Kasım tarihli commit'ler görünüyor. Raporları, plandaki günleri staj haftalarıma (haftada 2 gün) göre eşleştirerek hazırladım.
