"""
bert_matcher.py — BERT Semantic Similarity
Fix: Model now loaded with @st.cache_resource to avoid 30-second cold start on every reload.
"""

import streamlit as st


@st.cache_resource(show_spinner="Loading BERT model...")
def _load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")


def calculate_bert_similarity(text1: str, text2: str) -> float:
    """
    Calculate semantic similarity between resume and job description using BERT.
    Returns a score from 0 to 100.
    """
    if not text1.strip() or not text2.strip():
        return 0.0

    try:
        from sentence_transformers import util
        model = _load_model()
        embeddings = model.encode([text1, text2], convert_to_tensor=True)
        similarity = util.cos_sim(embeddings[0], embeddings[1])
        return round(float(similarity[0][0]) * 100, 2)
    except Exception as e:
        st.warning(f"BERT similarity failed: {e}")
        return 0.0


def get_top_matches(resume_text: str, job_descriptions: list) -> list:
    """
    Compare resume with multiple job descriptions.
    Returns sorted list of (jd, score) tuples.
    """
    results = []
    for jd in job_descriptions:
        score = calculate_bert_similarity(resume_text, jd)
        results.append((jd, score))
    results.sort(key=lambda x: x[1], reverse=True)
    return results
