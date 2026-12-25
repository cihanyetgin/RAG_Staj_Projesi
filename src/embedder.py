"""
=============================================================================
MODÜL: embedder.py
AÇIKLAMA: Metni "embedding"e (anlamı temsil eden sayı dizisine) çevirir.
          (Staj planı 11-12. gün)

Not: Bir soruyu ve bir doküman parçasını AYNI modelle sayıya çevirmek zorundayız.
     Yoksa aralarındaki yakınlık anlamsız olur.
=============================================================================
"""

import os
from typing import List

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import config


class Embedder:
    """sentence-transformers modelini saran küçük sınıf."""

    def __init__(self, model_adi: str = config.EMBEDDING_MODELI):
        from sentence_transformers import SentenceTransformer

        if model_adi not in config.MODEL_AYARLARI:
            raise ValueError(f"Bilinmeyen model: {model_adi!r}. Seçenekler: {list(config.MODEL_AYARLARI)}")
        self.model_adi = model_adi
        hf_adi, self.soru_oneki, self.parca_oneki = config.MODEL_AYARLARI[model_adi]
        # Model yerel önbellekte varsa internete gitmeden anında yükle;
        # yoksa (ilk kurulumda) Hugging Face'ten indir.
        try:
            self.model = SentenceTransformer(hf_adi, local_files_only=True)
        except Exception:
            self.model = SentenceTransformer(hf_adi)

    def embed_passages(self, metinler: List[str], batch_size: int = 16) -> List[List[float]]:
        """Doküman parçalarını vektöre çevirir."""
        girdi = [self.parca_oneki + m for m in metinler]
        vektorler = self.model.encode(girdi, normalize_embeddings=True, batch_size=batch_size)
        return vektorler.tolist()

    def embed_query(self, soru: str) -> List[float]:
        """Kullanıcının sorusunu vektöre çevirir."""
        vektor = self.model.encode(self.soru_oneki + soru, normalize_embeddings=True)
        return vektor.tolist()
