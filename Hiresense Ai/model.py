"""
model.py — ML Role Classifier Training Script
Fixes:
  - Added train_test_split (80/20)
  - Added classification_report with accuracy
  - Added class balance check and warning
  - Added cross-validation score
  - Prints model stats before saving
Run this script once to generate models/tfidf.pkl and models/classifier.pkl
"""

import os
import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, accuracy_score
from sklearn.utils.class_weight import compute_class_weight
import numpy as np
from utils import clean_text

# ── Load dataset ───────────────────────────────────────────────────────────────
print("=" * 60)
print("HireSense AI — Model Training")
print("=" * 60)

df = pd.read_csv("dataset/resumes.csv")
print(f"\n✓ Dataset loaded: {len(df)} rows, {df['job_role'].nunique()} unique roles")

# ── Class balance check ────────────────────────────────────────────────────────
print("\n── Class Distribution ──")
class_counts = df["job_role"].value_counts()
print(class_counts.to_string())

min_count = class_counts.min()
if min_count < 10:
    print(f"\n⚠  Warning: Some classes have fewer than 10 samples (min={min_count}).")
    print("   Consider collecting more data or removing rare classes for better accuracy.")

# ── Preprocess ─────────────────────────────────────────────────────────────────
df["cleaned"] = df["resume_text"].apply(clean_text)

X = df["cleaned"]
y = df["job_role"]

# ── Train/Test Split (80/20, stratified) ──────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y          # ensures same class ratio in train & test
)
print(f"\n✓ Train set: {len(X_train)} samples")
print(f"✓ Test set:  {len(X_test)} samples")

# ── TF-IDF Vectorizer ──────────────────────────────────────────────────────────
tfidf = TfidfVectorizer(
    max_features=5000,
    ngram_range=(1, 2),     # unigrams + bigrams
    sublinear_tf=True,      # log scaling for TF
    min_df=2,               # ignore very rare terms
)
X_train_vec = tfidf.fit_transform(X_train)
X_test_vec  = tfidf.transform(X_test)

# ── Model Training ─────────────────────────────────────────────────────────────
model = LogisticRegression(
    max_iter=1000,
    C=1.0,
    class_weight="balanced",   # handles class imbalance automatically
    solver="lbfgs",
    multi_class="multinomial",
)
model.fit(X_train_vec, y_train)

# ── Evaluation ─────────────────────────────────────────────────────────────────
y_pred = model.predict(X_test_vec)
acc = accuracy_score(y_test, y_pred)

print("\n── Test Set Results ──")
print(f"Accuracy: {acc * 100:.1f}%")
print("\n── Classification Report ──")
print(classification_report(y_test, y_pred, zero_division=0))

# ── Cross-Validation (5-fold) ──────────────────────────────────────────────────
print("── Cross-Validation (5-fold) ──")
X_all_vec = tfidf.transform(X)   # vectorize full dataset for CV
cv_scores = cross_val_score(model, X_all_vec, y, cv=5, scoring="accuracy")
print(f"CV Accuracy: {cv_scores.mean() * 100:.1f}% ± {cv_scores.std() * 100:.1f}%")

# ── Save models ────────────────────────────────────────────────────────────────
os.makedirs("models", exist_ok=True)
joblib.dump(tfidf,  "models/tfidf.pkl")
joblib.dump(model,  "models/classifier.pkl")

print("\n✅ Models saved to models/tfidf.pkl and models/classifier.pkl")
print("=" * 60)
