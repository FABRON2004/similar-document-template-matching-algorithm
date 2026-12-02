"""
classifier.py
-------------
Trained document-category classifier (TF-IDF word + char n-grams -> logistic
regression). Produces probabilities that sum to 100% across the categories,
so the percentages are comparable to each other (unlike raw cosine scores).

Train / retrain with:  python training/train.py
"""
from functools import lru_cache
from pathlib import Path

import numpy as np

MODEL_PATH = Path(__file__).parent / "category_model.joblib"
MAX_CHARS = 5000
UNCERTAIN_BELOW = 0.50  # top probability under this -> flag as uncertain

LABELS = {"business": "Business", "education": "Education", "financial": "Financial",
          "medical": "Medical", "other": "Other"}


_FILLER = set("lorem ipsum dolor dolar sit amet ame consectetuer adipiscing elit elt lit aenean commodo "
              "ligula eget massa sociis natoque cum".split())


def strip_filler(text: str) -> str:
    """Remove 'Lorem ipsum' placeholder words (templates are full of them and
    they carry no information about the document's real category)."""
    import re
    return " ".join(w for w in text.split() if re.sub(r"[^a-z]", "", w.lower()) not in _FILLER)


@lru_cache(maxsize=1)
def _load():
    import joblib
    return joblib.load(MODEL_PATH)


def classify(text: str) -> dict:
    bundle = _load()
    pipe, T, classes = bundle["pipeline"], bundle["temperature"], bundle["classes"]
    z = pipe.decision_function([strip_filler(text).strip()[:MAX_CHARS]])[0] / T
    p = np.exp(z - z.max())
    p /= p.sum()
    results = sorted(
        ({"key": c, "label": LABELS.get(c, c.title()), "probability": round(float(v), 4)}
         for c, v in zip(classes, p)),
        key=lambda r: r["probability"], reverse=True,
    )
    return {"results": results, "top": results[0]["key"],
            "uncertain": results[0]["probability"] < UNCERTAIN_BELOW or results[0]["key"] == "other"}
