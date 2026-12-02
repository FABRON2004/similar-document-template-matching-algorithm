"""Train the category classifier: TF-IDF (word + char n-grams) -> logistic regression."""
import random, re, sys, json
from pathlib import Path
import joblib, numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, log_loss
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline, make_union
sys.path.insert(0, str(Path(__file__).parent))
from generate_synthetic import build
from handwritten_eval import EVAL

ROOT = Path(__file__).parent
random.seed(0)
MAX_CHARS = 5000

def clean(t): return re.sub(r"[ \t]+", " ", str(t)).strip()[:MAX_CHARS]

syn = build(n_per_class=500, seed=1)
MT = ROOT / "mtsamples.csv"
if not MT.exists():
    import urllib.request
    print("Downloading MTSamples (CC0 medical transcriptions)...")
    urllib.request.urlretrieve("https://raw.githubusercontent.com/socd06/medical-nlp/master/data/mtsamples.csv", MT)
med = pd.read_csv(MT)
med = med[med.transcription.fillna("").str.len() > 200].sample(400, random_state=0)
syn["medical"] = syn["medical"][:230] + [clean(__import__("generate_synthetic").window(t)) for t in med.transcription]

X, y = [], []
for label, docs in syn.items():
    X += [clean(d) for d in docs]; y += [label] * len(docs)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=0)

def make():
    feats = make_union(
        TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2, lowercase=True, stop_words="english"),
        TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, min_df=3, max_features=60000),
    )
    return make_pipeline(feats, LogisticRegression(C=2, class_weight="balanced", max_iter=2000))

model = make().fit(Xtr, ytr)
print("== held-out split of training distribution ==")
print(classification_report(yte, model.predict(Xte), digits=3))

ev_x = [clean(t) for _, t in EVAL]; ev_y = [l for l, _ in EVAL]
pred = model.predict(ev_x); proba = model.predict_proba(ev_x)
acc = np.mean(np.array(pred) == np.array(ev_y))
print(f"== independent hand-written set: {acc:.1%} ({sum(p==t for p,t in zip(pred,ev_y))}/{len(ev_y)}) ==")
for (t, txt), p, pr in zip(EVAL, pred, proba):
    flag = "" if p == t else "   <-- WRONG"
    print(f"  true={t:9s} pred={p:9s} conf={pr.max():.2f}{flag}")

# final model: refit on everything, then fit one temperature on both hand-written sets
final = make().fit(X, y)
from handwritten_eval2 import EVAL2
cx = ev_x + [clean(t) for _, t in EVAL2]; cy = ev_y + [l for l, _ in EVAL2]
cls = list(final.classes_); z = final.decision_function(cx)
def probs(T):
    p = np.exp(z / T - (z / T).max(1, keepdims=True)); return p / p.sum(1, keepdims=True)
T = min([1.0, 0.8, 0.6, 0.5, 0.4, 0.3, 0.25, 0.2], key=lambda T: log_loss(cy, probs(T), labels=cls))
p = probs(T); ok = np.array([cls[i] for i in p.argmax(1)]) == np.array(cy)
print(f"temperature={T}; mean top-prob correct={p.max(1)[ok].mean():.2f} wrong={p.max(1)[~ok].mean():.2f} (acc {ok.mean():.1%} on {len(cy)} docs)")
out = ROOT.parent / "app" / "category_model.joblib"
joblib.dump({"pipeline": final, "temperature": T, "classes": [str(c) for c in cls]}, out, compress=3)
print("saved", out, f"{out.stat().st_size/1e6:.1f} MB; classes:", list(final.classes_))
