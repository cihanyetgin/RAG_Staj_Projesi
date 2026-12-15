# Hafta 1 İlerleme Raporu

**Öğrenci:** Cihan Yetgin  **Proje:** Kaynak gösterimli RAG tabanlı soru-cevap sistemi
**Depo:** https://github.com/cihanyetgin/RAG_Staj_Projesi

## Yapılan işler

| Gün | Görev | Çıktı | Durum |
|---|---|---|---|
| 1 | RAG mimarisinin incelenmesi | [Araştırma notu](hafta1_arastirma_notu.md) bölüm 1-2 | ✅ |
| 2 | Kavram araştırması (embedding, chunking, top-k, hallucination) | [Araştırma notu](hafta1_arastirma_notu.md) | ✅ (taslak) |
| 3 | Araç karşılaştırması ve seçim | [Araç tablosu](hafta1_arac_ve_mimari.md) | ✅ |
| 4 | Sanal ortam, kütüphaneler, Git, ilk commit | `.venv`, `requirements.txt`, GitHub deposu | ✅ |
| 5 | Mimari diyagramı ve modül listesi | [Mimari](hafta1_arac_ve_mimari.md) | ✅ |

Plan dışı ilerleme: Hafta 2'den `document_loader.py` (PDF/DOCX/TXT okuma, temizleme, sayfa metadata'sı) yazıldı ve 3 örnek dokümanla test edildi.

## Karşılaşılan sorunlar ve çözümler

| Sorun | Çözüm |
|---|---|
| Terminal, yeni kurulan `git` komutunu tanımadı | Terminal kapatılıp yeniden açıldı (PATH güncellemesi yeni oturumda geçerli olur). |
| Örnek PDF'te Türkçe karakterler bozuk okundu | Varsayılan font Türkçe harfleri içermiyordu; Arial fontu PDF'e gömülerek yeniden üretildi (`scripts/olustur_ornek_pdf.py`). |
| PDF'ten gelen görünmez "soft hyphen" karakteri | `clean_text` fonksiyonuna temizleme eklendi. |

## Gelecek hafta (Hafta 2)

1. Metin temizleme fonksiyonlarını genişletmek (tekrar eden başlık/altlık, sayfa sonu).
2. Chunking stratejilerini denemek: sabit uzunluk, overlap, paragraf bazlı.
3. Her chunk'a metadata eklemek (dosya, sayfa, chunk no).
4. `document_loader` + `chunker` modüllerini birleştirip örnek testler yazmak.
