# 🤖 HireSense AI — Smart ATS Resume Screening System
### v5.0 — Fixed & Improved Edition

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-red?style=for-the-badge&logo=streamlit)
![SpaCy](https://img.shields.io/badge/SpaCy-3.7%2B-050505?style=for-the-badge)
![BERT](https://img.shields.io/badge/BERT-SentenceTransformers-orange?style=for-the-badge)

---

## 🌟 Key Features

- **📄 Multi-Format Resume Support** — PDF (pdfplumber + PyPDF2), DOCX, scanned images (OCR via Tesseract)
- **🧠 BERT Semantic Matching** — sentence-transformers `all-MiniLM-L6-v2` for deep semantic similarity
- **🎯 ML Role Prediction** — TF-IDF + Logistic Regression trained on real resume data
- **⚡ ATS Scoring** — logarithmic skill scoring + experience + soft skills (max 100)
- **📊 Candidate Ranking** — multi-resume batch upload with side-by-side comparison chart
- **🚀 Rich Learning Roadmap** — missing skills with resource links, hours, difficulty levels
- **📥 PDF Report Export** — full candidate evaluation downloadable as PDF
- **🕒 Live Dashboard** — real-time clock, session analytics, dark glassmorphic UI

---

## 🛠️ Tech Stack

| Layer           | Technology                                      |
|-----------------|-------------------------------------------------|
| UI              | Streamlit                                       |
| NLP Engine      | spaCy `en_core_web_sm`                          |
| Semantic Match  | sentence-transformers (BERT `all-MiniLM-L6-v2`) |
| ML Classifier   | scikit-learn TF-IDF + LogisticRegression        |
| PDF Parser      | pdfplumber, PyPDF2                              |
| DOCX Parser     | python-docx                                     |
| OCR             | pytesseract + pdf2image + Pillow                |
| Report Export   | ReportLab                                       |
| Charts          | Plotly                                          |

---

## 🚀 Setup & Run

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Download spaCy model + setup environment
```bash
python setup_models.py
```

### Step 3 — Train the ML classifier (first time only)
```bash
python model.py
```
This prints accuracy, classification report, and 5-fold cross-validation score before saving.

### Step 4 — Run the app
```bash
streamlit run app.py
```
Opens at → **http://localhost:8501**

---

## 📂 Project Structure

```
├── app.py                    Main Streamlit UI (3 pages)
├── advanced_resume_parser.py NLP parsing, OCR, contact extraction
├── bert_matcher.py           BERT semantic similarity (cached)
├── recommender.py            ATS scoring + job matching
├── roadmap.py                Rich skill gap roadmap with resources
├── utils.py                  Skill databases + text cleaning
├── model.py                  ML classifier training script
├── setup_models.py           Environment setup script
├── requirements.txt          All pip dependencies (UTF-8 clean)
├── models/
│   ├── tfidf.pkl             Trained TF-IDF vectorizer
│   └── classifier.pkl        Trained LogisticRegression model
├── dataset/
│   └── resumes.csv           Training dataset
└── .streamlit/
    └── config.toml           Upload size limit config
```

---

## ✅ Fixes Applied (v5.0)

| # | Issue | Fix |
|---|-------|-----|
| 1 | `requirements.txt` had null bytes in plotly line | Recreated clean in UTF-8 |
| 2 | BERT model loaded on every app start (30s freeze) | Wrapped in `@st.cache_resource` |
| 3 | Bare `except:` blocks hid real errors | Replaced with `except Exception as e` + logging |
| 4 | ATS score formula capped unfairly (10 skills = 15 skills) | Logarithmic scaling |
| 5 | `model.py` had no train/test split or accuracy | Added `train_test_split` + `classification_report` + cross-validation |
| 6 | `roadmap.py` only generated "Step N: Learn X" | Rich roadmap with links, hours, difficulty, phases |
| 7 | Experience detection missed date ranges "2019-2023" | Added regex for all common date range formats |
| 8 | `resume_parser.py` was dead commented-out code | Deleted |
| 9 | Ranking page had no visual comparison | Added grouped bar chart (ATS vs BERT per candidate) |
| 10 | Roadmap rendering in app.py broke with new dict format | `render_roadmap_rich()` handles both dict and string formats |

---

## 📄 License
MIT License — HireSense AI Team
