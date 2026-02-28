import logging
from typing import Dict
from transformers import pipeline, AutoTokenizer, AutoModel
import torch
import numpy as np

logger = logging.getLogger(__name__)


class NLPModel:
    def __init__(self):
        try:
            # sentiment using DistilBERT fine-tuned on SST-2
            self.sentiment = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
            # tokenizer and model for embeddings
            self.tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
            self.model = AutoModel.from_pretrained("distilbert-base-uncased")
        except Exception as e:
            logger.exception("Failed to load NLP models: %s", e)
            # degrade gracefully by setting to None
            self.sentiment = None
            self.tokenizer = None
            self.model = None

    def _embed(self, text: str) -> np.ndarray:
        if not self.model or not self.tokenizer:
            return np.zeros(768)
        try:
            inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
            with torch.no_grad():
                outputs = self.model(**inputs)
            # mean pooling of last hidden state
            last_hidden = outputs.last_hidden_state.squeeze(0)
            emb = last_hidden.mean(dim=0).cpu().numpy()
            return emb
        except Exception as e:
            logger.exception("Embedding failed: %s", e)
            return np.zeros(768)

    def analyze_text(self, text: str) -> Dict:
        """Return tone_score, sentiment_score, professionalism_score in 0..1 range"""
        try:
            if not text or text.strip() == "":
                return {"tone_score": 0.5, "sentiment_score": 0.5, "professionalism_score": 0.5}

            # sentiment
            sentiment_score = 0.5
            try:
                if self.sentiment:
                    r = self.sentiment(text[:512])[0]
                    label = r.get("label", "NEUTRAL")
                    score = r.get("score", 0.5)
                    if label.upper() in ("POSITIVE", "LABEL_1"):
                        sentiment_score = float(score)
                    else:
                        sentiment_score = float(1.0 - score)
            except Exception:
                sentiment_score = 0.5

            # tone_score: using embedding similarity to a "professional" prototype
            emb = self._embed(text)
            # simple synthetic professional prototype vector (zeros) -> use norm as proxy
            tone_score = float(np.tanh(np.linalg.norm(emb) / 100.0)) if emb is not None else 0.5

            # professionalism heuristics: length, presence of courtesy words, absence of slang
            txt = text.lower()
            words = txt.split()
            length_factor = min(1.0, len(words) / 50.0)
            courtesy = sum(1 for w in ["please", "thank", "appreciate", "regards"] if w in txt)
            slang = sum(1 for w in ["gonna", "wanna", "ain't", "ya"] if w in txt)
            professionalism_score = max(0.0, min(1.0, 0.5 * length_factor + 0.3 * (courtesy > 0) + 0.2 * (1 - min(1, slang)) ))

            return {
                "tone_score": float(np.clip(tone_score, 0.0, 1.0)),
                "sentiment_score": float(np.clip(sentiment_score, 0.0, 1.0)),
                "professionalism_score": float(np.clip(professionalism_score, 0.0, 1.0)),
            }
        except Exception as e:
            logger.exception("analyze_text failed: %s", e)
            return {"tone_score": 0.5, "sentiment_score": 0.5, "professionalism_score": 0.5}


if __name__ == "__main__":
    nm = NLPModel()
    print(nm.analyze_text("I am excited about this opportunity and I appreciate your time. Thank you."))
