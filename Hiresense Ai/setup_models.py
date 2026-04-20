"""
setup_models.py — Environment Setup Script
Run this once before starting the app.
"""

import os
import subprocess
import sys


def setup():
    print("=" * 50)
    print("HireSense AI — Environment Setup")
    print("=" * 50)

    # 1. spaCy model
    try:
        import spacy
        try:
            spacy.load("en_core_web_sm")
            print("[✓] spaCy model 'en_core_web_sm' found.")
        except OSError:
            print("[!] Downloading spaCy model 'en_core_web_sm'...")
            result = subprocess.run(
                [sys.executable, "-m", "spacy", "download", "en_core_web_sm"],
                capture_output=True, text=True
            )
            if result.returncode == 0:
                print("[✓] spaCy model downloaded successfully.")
            else:
                print(f"[✗] spaCy download failed: {result.stderr}")
    except ImportError:
        print("[✗] spaCy not installed. Run: pip install spacy")

    # 2. NLTK data
    try:
        import nltk
        nltk.download("punkt",     quiet=True)
        nltk.download("stopwords", quiet=True)
        print("[✓] NLTK data ready.")
    except ImportError:
        print("[!] NLTK not installed. Skipping.")

    # 3. Models directory
    os.makedirs("models", exist_ok=True)
    print("[✓] models/ directory ready.")

    # 4. Check if models exist
    tfidf_path = os.path.join("models", "tfidf.pkl")
    clf_path   = os.path.join("models", "classifier.pkl")
    if os.path.exists(tfidf_path) and os.path.exists(clf_path):
        print("[✓] ML models found (tfidf.pkl, classifier.pkl).")
    else:
        print("[!] ML models not found. Run 'python model.py' to train them.")

    print("\n" + "=" * 50)
    print("Setup complete! Run with: streamlit run app.py")
    print("=" * 50)


if __name__ == "__main__":
    setup()
