"""
=============================================================================
MODÜL: config.py
AÇIKLAMA: Projenin ortak ayarları. Model adı, klasör yolları, chunk ayarları
          gibi değerler tek yerde durur; böylece başka dosyalarda sayı/yol
          tekrar yazılmaz.
=============================================================================
"""

from pathlib import Path

PROJE_KLASORU = Path(__file__).resolve().parent.parent
DATA_KLASORU = PROJE_KLASORU / "data"
CHROMA_KLASORU = PROJE_KLASORU / "chroma_db"   # vektör veritabanının diskte durduğu yer
KOLEKSIYON_ADI = "dokumanlar"

# Chunk ayarları (Hafta 4'teki deneyle seçildi)
CHUNK_STRATEJISI = "paragraph"
CHUNK_BOYUTU = 500
CHUNK_OVERLAP = 50

# Soru geldiğinde kaç parça getirilsin?
# Başarı ölçütü: en az 3. 15. gündeki retrieval testinde top_k=3 ile %93.3,
# top_k=5 ile %100 başarı alındığı için varsayılan 5 seçildi.
TOP_K = 5

# Benzerlik skoru eşiği (multilingual-e5-small için 15. günde ölçüldü):
# Konu dışı sorular <= 0.79, dokümandaki sorular >= 0.86 çıktı; ara eşik 0.82.
MIN_BENZERLIK_ESIGI = 0.82
MAX_SORU_UZUNLUGU = 1000  # Çok uzun / hatalı soru girişlerini engellemek için sınır

# LLM varsayılanları (.env dosyasındaki anahtara göre otomatik seçilir)
GEMINI_MODEL = "gemini-3.5-flash-lite"
GROQ_MODEL = "llama-3.3-70b-versatile"
OLLAMA_MODEL = "qwen2.5:3b"
OLLAMA_URL = "http://localhost:11434"

# Embedding modelleri: kısa ad -> (Hugging Face adı, soru öneki, parça öneki)
# "query: " / "passage: " önekleri e5 modellerinin eğitiminde kullanıldığı için gerekli.
MODEL_AYARLARI = {
    "paraphrase-multilingual-MiniLM-L12-v2": ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "", ""),
    "multilingual-e5-small": ("intfloat/multilingual-e5-small", "query: ", "passage: "),
    "multilingual-e5-base": ("intfloat/multilingual-e5-base", "query: ", "passage: "),
}

# Kullanılan model (11. gündeki karşılaştırmada en iyi hız/doğruluk dengesini veren model)
EMBEDDING_MODELI = "multilingual-e5-small"
