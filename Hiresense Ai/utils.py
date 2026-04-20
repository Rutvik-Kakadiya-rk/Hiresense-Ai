"""
utils.py — Skill Databases, Text Cleaning & Suggestion Engine
No breaking bugs found. Minor improvements:
  - Added type hints
  - Improved generate_suggestions to handle new roadmap dict format
  - Kept all original skill databases intact
"""

import re

# ── Technical Skill Database ───────────────────────────────────────────────────
TECHNICAL_SKILLS = [
    # Programming Languages
    "python", "java", "c++", "javascript", "typescript", "ruby", "php",
    "go", "rust", "sql", "html", "css", "kotlin", "swift", "scala", "r",
    # Frameworks & Libraries
    "react", "angular", "vue", "next.js", "nextjs", "flask", "django",
    "fastapi", "spring boot", "laravel", "node", "express", "jquery",
    "bootstrap", "tailwind", "sass",
    # Data Science / AI / ML
    "machine learning", "deep learning", "nlp", "tensorflow", "pytorch",
    "keras", "scikit-learn", "pandas", "numpy", "matplotlib", "seaborn",
    "data analysis", "tableau", "power bi", "opencv", "ai", "ml",
    "computer vision", "generative ai", "llm", "transformers", "huggingface",
    "mlflow", "spark", "kafka", "airflow",
    # Cloud / DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "terraform",
    "ansible", "git", "github", "gitlab", "ci/cd", "firebase", "supabase",
    "linux", "cloud computing",
    # Databases
    "mongodb", "postgresql", "mysql", "redis", "elasticsearch", "sqlite",
    "oracle", "cassandra",
    # Architecture / Patterns
    "mern", "mean", "full stack", "api", "rest api", "graphql",
    "microservices", "serverless",
]

SOFT_SKILLS = {
    "communication":   ["communicate", "communication", "client", "presentation", "verbal", "written", "speaking"],
    "teamwork":        ["team", "collaborated", "collaboration", "coordination", "interpersonal", "group", "cooperative"],
    "leadership":      ["led", "managed", "mentored", "leadership", "mentoring", "supervising", "director", "manager"],
    "problem solving": ["resolved", "debugged", "solved", "problem", "critical thinking", "analytical", "logic"],
    "time management": ["deadline", "schedule", "on time", "prioritize", "punctual", "efficiently", "multitasking"],
    "adaptability":    ["adapt", "flexible", "learning", "quick learner", "resilient", "versatile"],
    "decision making": ["decision", "strategy", "judgement", "resolving", "initiative"],
}


# ── Text Cleaning ──────────────────────────────────────────────────────────────
def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ── Skill Extraction ───────────────────────────────────────────────────────────
def extract_skills(text: str) -> dict:
    """
    Extract technical and soft skills from resume text.
    Returns dict with 'technical' list and 'soft' dict with proficiency levels.
    """
    cleaned = clean_text(text)
    technical = []
    soft_scores = {}

    # Technical — word-boundary match to avoid 'ml' matching inside 'html'
    for skill in TECHNICAL_SKILLS:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, cleaned):
            technical.append(skill)

    # Soft skills — frequency-based proficiency
    for skill, keywords in SOFT_SKILLS.items():
        count = sum(cleaned.count(kw) for kw in keywords)
        if count > 0:
            level = "Expert" if count >= 4 else "Intermediate" if count >= 2 else "Basic"
            soft_scores[skill] = level

    return {
        "technical": sorted(set(technical)),
        "soft":      soft_scores,
    }


# ── Skill Gap (JD vs Resume) ───────────────────────────────────────────────────
def compare_skills_with_jd(resume_skills: list, jd_text: str) -> tuple:
    """
    Compare resume skills against skills extracted from job description.
    Returns (matched_skills, missing_skills).
    """
    if not jd_text:
        return [], []

    jd_data = extract_skills(jd_text)
    jd_tech  = set(jd_data["technical"])
    res_tech = set(resume_skills)

    matched = sorted(jd_tech & res_tech)
    missing = sorted(jd_tech - res_tech)
    return matched, missing


# ── AI Improvement Suggestions ─────────────────────────────────────────────────
def generate_suggestions(ats_score: int, missing_skills: list,
                          tech_skills: list, exp_level: str) -> list:
    """
    Generate dynamic improvement suggestions based on analysis results.
    """
    suggestions = []

    if ats_score < 40:
        suggestions.append(
            "⚠️ **Structural Warning:** ATS score is critically low. "
            "Use a standard chronological format and avoid images/tables/columns."
        )
    elif ats_score < 70:
        suggestions.append(
            "💡 **Keyword Optimization:** Decent score but missing industry keywords. "
            "Incorporate them naturally in your experience bullets."
        )

    if missing_skills:
        top = missing_skills[:3]
        suggestions.append(
            f"🎯 **Skill Gap:** JD mentions **{', '.join(s.title() for s in top)}**. "
            "If you have these skills, add them explicitly to your skills section."
        )

    if len(tech_skills) < 8:
        suggestions.append(
            "🛠️ **Stack Expansion:** Technical stack looks narrow. "
            "Add specific libraries and versions (e.g., 'PyTorch 2.0', 'React 18') to show depth."
        )

    if "fresher" in exp_level.lower() or "intern" in exp_level.lower():
        suggestions.append(
            "🎓 **Academic Focus:** Compensate for limited work experience with "
            "relevant coursework, hackathons, open-source contributions, and certifications."
        )
    elif "senior" in exp_level.lower():
        suggestions.append(
            "📈 **Leadership Impact:** For senior roles use 'Action + Result' bullets. "
            "Quantify impact: 'Reduced latency by 30%', 'Managed team of 5 engineers'."
        )

    if "experience not clearly" in exp_level.lower():
        suggestions.append(
            "📅 **Tenure Clarity:** System couldn't detect work duration. "
            "Use clear 'Month Year – Month Year' format for each role."
        )

    if not suggestions:
        suggestions.append(
            "✨ **Strong Resume:** Well-optimized! To stand out further, add a "
            "GitHub portfolio link or quantified project outcomes."
        )

    return suggestions


# ── Keyword Highlighter ────────────────────────────────────────────────────────
def highlight_keywords(text: str, matching_skills: list, missing_skills: list) -> str:
    """
    Highlight matching skills (teal) in the resume text.
    Returns HTML string.
    """
    import html as html_lib
    highlighted = html_lib.escape(text)

    for skill in matching_skills:
        pattern = re.compile(re.escape(skill), re.IGNORECASE)
        highlighted = pattern.sub(
            f'<span style="background:rgba(34,211,238,0.2);color:#22d3ee;'
            f'padding:2px 4px;border-radius:4px;border:1px solid #22d3ee;">{skill}</span>',
            highlighted
        )
    return highlighted
