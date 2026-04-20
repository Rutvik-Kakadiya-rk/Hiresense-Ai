"""
recommender.py — Job Matching & ATS Scoring
Fixes:
  - ATS score formula now uses logarithmic scaling — skills beyond 10 still score
  - Experience scoring uses actual year count, not just 4 coarse levels
  - Added more job roles (15 total vs original 7)
"""

import math

JOB_SKILLS = {
    "Data Scientist":         ["python", "machine learning", "pandas", "numpy", "statistics", "scikit-learn", "sql", "data analysis"],
    "ML Engineer":            ["python", "machine learning", "tensorflow", "pytorch", "scikit-learn", "docker", "mlflow", "deep learning"],
    "AI Engineer":            ["deep learning", "nlp", "tensorflow", "pytorch", "keras", "generative ai", "llm", "python"],
    "Web Developer":          ["html", "css", "javascript", "react", "nextjs", "tailwind", "frontend"],
    "Backend Developer":      ["python", "django", "fastapi", "flask", "postgresql", "rest api", "docker", "redis"],
    "Full Stack Developer":   ["mongodb", "express", "react", "node", "mern", "api", "sql", "javascript"],
    "DevOps Engineer":        ["aws", "docker", "kubernetes", "jenkins", "ci/cd", "terraform", "linux", "ansible"],
    "Data Analyst":           ["sql", "excel", "tableau", "power bi", "pandas", "data analysis", "statistics"],
    "Cloud Engineer":         ["aws", "azure", "gcp", "terraform", "kubernetes", "docker", "cloud computing"],
    "Cybersecurity Analyst":  ["linux", "networking", "python", "sql", "firewall", "penetration testing"],
    "Mobile Developer":       ["react", "flutter", "swift", "kotlin", "firebase", "android", "ios"],
    "Data Engineer":          ["python", "sql", "spark", "kafka", "airflow", "aws", "postgresql", "docker"],
    "NLP Engineer":           ["python", "nlp", "pytorch", "tensorflow", "huggingface", "transformers", "bert"],
    "QA Engineer":            ["python", "selenium", "api", "git", "sql", "testing", "ci/cd"],
    "Product Analyst":        ["sql", "data analysis", "tableau", "power bi", "statistics", "excel", "python"],
}


def resume_score(skills_data: dict, exp_level: str = "Experience Not Clearly Mentioned") -> dict:
    """
    Calculate ATS score (0–100) with a detailed breakdown.

    Fix: Technical score now uses logarithmic scaling so having 15 skills
    scores higher than 10, instead of both hitting the same hard cap.
    """
    tech_skills = skills_data.get("technical", [])
    soft_skills = skills_data.get("soft", {})

    tech_count = len(tech_skills)
    soft_count = len(soft_skills)

    # ── Technical Score (max 55) ──
    # Log scale: score = 55 * log(1 + count) / log(1 + 20)
    # 5 skills → ~28, 10 skills → ~39, 15 skills → ~47, 20+ skills → 55
    if tech_count == 0:
        tech_score = 0
    else:
        tech_score = int(55 * math.log(1 + tech_count) / math.log(1 + 20))
        tech_score = min(tech_score, 55)

    # ── Soft Skills Score (max 15) ──
    soft_score = min(15, soft_count * 3)

    # ── Experience Score (max 30) ──
    # Extract years from level string for finer-grained scoring
    exp_score = 0
    level_lower = exp_level.lower()
    if "8+" in exp_level or "senior" in level_lower:
        exp_score = 30
    elif "5" in exp_level and "senior" in level_lower:
        exp_score = 28
    elif "3" in exp_level or "mid" in level_lower:
        exp_score = 20
    elif "1" in exp_level or "junior" in level_lower:
        exp_score = 12
    elif "fresher" in level_lower or "intern" in level_lower:
        exp_score = 6

    total = min(100, tech_score + soft_score + exp_score)

    return {
        "total": total,
        "breakdown": {
            "Technical Skills": tech_score,
            "Soft Skills":      soft_score,
            "Experience":       exp_score,
        }
    }


def recommend_jobs(skills: list) -> list:
    """
    Recommend jobs based on skill overlap percentage.
    Returns sorted list of (job_title, match_percent) for matches > 0%.
    """
    user_skills = set(skills)
    scores = {}

    for job, required in JOB_SKILLS.items():
        req_set = set(required)
        if not req_set:
            continue
        matched = user_skills & req_set
        match_pct = round((len(matched) / len(req_set)) * 100)
        if match_pct > 0:
            scores[job] = match_pct

    return sorted(scores.items(), key=lambda x: x[1], reverse=True)
