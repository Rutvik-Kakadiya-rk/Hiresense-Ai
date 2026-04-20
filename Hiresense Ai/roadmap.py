"""
roadmap.py — Career Growth & Skill Gap Generator
Fix: Now generates rich learning roadmap with:
  - Free resource links (Coursera, YouTube, official docs)
  - Estimated learning hours
  - Difficulty level per skill
  - Grouped by phase (Foundation → Core → Advanced)
"""

JOB_ROLE_SKILLS = {
    "Data Scientist":        ["python", "sql", "statistics", "machine learning", "pandas", "scikit-learn", "data analysis"],
    "ML Engineer":           ["python", "pytorch", "tensorflow", "scikit-learn", "mlflow", "docker", "deep learning"],
    "AI Engineer":           ["python", "deep learning", "nlp", "pytorch", "llm", "generative ai", "transformers"],
    "Web Developer":         ["html", "css", "javascript", "react", "nextjs", "tailwind", "node"],
    "Backend Developer":     ["python", "fastapi", "django", "postgresql", "rest api", "docker", "redis"],
    "Full Stack Developer":  ["javascript", "react", "node", "mongodb", "express", "sql", "docker"],
    "DevOps Engineer":       ["linux", "docker", "kubernetes", "aws", "terraform", "ci/cd", "jenkins"],
    "Data Analyst":          ["sql", "excel", "pandas", "tableau", "power bi", "statistics", "data analysis"],
    "Cloud Engineer":        ["aws", "azure", "gcp", "terraform", "kubernetes", "docker", "linux"],
    "Data Engineer":         ["python", "sql", "spark", "kafka", "airflow", "aws", "docker"],
    "NLP Engineer":          ["python", "nlp", "pytorch", "transformers", "huggingface", "deep learning"],
    "Mobile Developer":      ["react", "flutter", "firebase", "kotlin", "swift"],
    "Digital Marketer":      ["seo", "google analytics", "content strategy", "social media", "email marketing"],
}

# Rich resource database per skill
SKILL_RESOURCES = {
    "python": {
        "hours": 40, "level": "Beginner",
        "resources": [
            ("Python Official Docs", "https://docs.python.org/3/tutorial/"),
            ("CS50P – Harvard (Free)", "https://cs50.harvard.edu/python/"),
            ("Python for Everybody – Coursera", "https://www.coursera.org/specializations/python"),
        ]
    },
    "machine learning": {
        "hours": 80, "level": "Intermediate",
        "resources": [
            ("ML Specialization – Andrew Ng (Coursera)", "https://www.coursera.org/specializations/machine-learning-introduction"),
            ("Fast.ai Practical ML (Free)", "https://course.fast.ai/"),
            ("Scikit-learn Docs", "https://scikit-learn.org/stable/user_guide.html"),
        ]
    },
    "deep learning": {
        "hours": 100, "level": "Advanced",
        "resources": [
            ("Deep Learning Specialization – Coursera", "https://www.coursera.org/specializations/deep-learning"),
            ("MIT 6.S191 Deep Learning (Free)", "http://introtodeeplearning.com/"),
            ("3Blue1Brown Neural Nets – YouTube", "https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi"),
        ]
    },
    "pytorch": {
        "hours": 50, "level": "Intermediate",
        "resources": [
            ("PyTorch Official Tutorials (Free)", "https://pytorch.org/tutorials/"),
            ("PyTorch for Deep Learning – Zero to Mastery", "https://www.learnpytorch.io/"),
            ("PyTorch YouTube Playlist", "https://www.youtube.com/playlist?list=PLqnslRFeH2UrcDBWF5mfPGpqQDSta6VK4"),
        ]
    },
    "tensorflow": {
        "hours": 50, "level": "Intermediate",
        "resources": [
            ("TensorFlow Official Docs (Free)", "https://www.tensorflow.org/tutorials"),
            ("TensorFlow Developer Certificate – Coursera", "https://www.coursera.org/professional-certificates/tensorflow-in-practice"),
        ]
    },
    "nlp": {
        "hours": 60, "level": "Advanced",
        "resources": [
            ("Stanford CS224N NLP (Free)", "https://web.stanford.edu/class/cs224n/"),
            ("Hugging Face NLP Course (Free)", "https://huggingface.co/learn/nlp-course/"),
            ("Natural Language Processing – Coursera", "https://www.coursera.org/specializations/natural-language-processing"),
        ]
    },
    "sql": {
        "hours": 20, "level": "Beginner",
        "resources": [
            ("SQLZoo (Free Interactive)", "https://sqlzoo.net/"),
            ("Mode SQL Tutorial (Free)", "https://mode.com/sql-tutorial/"),
            ("SQL for Data Science – Coursera", "https://www.coursera.org/learn/sql-for-data-science"),
        ]
    },
    "docker": {
        "hours": 25, "level": "Intermediate",
        "resources": [
            ("Docker Official Get Started (Free)", "https://docs.docker.com/get-started/"),
            ("Docker & Kubernetes – Udemy", "https://www.udemy.com/course/docker-kubernetes-the-practical-guide/"),
            ("TechWorld with Nana – YouTube (Free)", "https://www.youtube.com/c/TechWorldwithNana"),
        ]
    },
    "kubernetes": {
        "hours": 40, "level": "Advanced",
        "resources": [
            ("Kubernetes Official Docs (Free)", "https://kubernetes.io/docs/tutorials/"),
            ("KodeKloud K8s Course", "https://kodekloud.com/courses/kubernetes-for-the-absolute-beginners-hands-on/"),
            ("TechWorld Nana K8s – YouTube (Free)", "https://www.youtube.com/watch?v=X48VuDVv0do"),
        ]
    },
    "aws": {
        "hours": 60, "level": "Intermediate",
        "resources": [
            ("AWS Skill Builder (Free)", "https://skillbuilder.aws/"),
            ("AWS Cloud Practitioner – Udemy", "https://www.udemy.com/course/aws-certified-cloud-practitioner-new/"),
            ("AWS Documentation", "https://docs.aws.amazon.com/"),
        ]
    },
    "react": {
        "hours": 40, "level": "Intermediate",
        "resources": [
            ("React Official Docs (Free)", "https://react.dev/learn"),
            ("Full Stack Open – React (Free)", "https://fullstackopen.com/en/"),
            ("React – Scrimba (Free)", "https://scrimba.com/learn/learnreact"),
        ]
    },
    "pandas": {
        "hours": 20, "level": "Beginner",
        "resources": [
            ("Pandas Official Docs (Free)", "https://pandas.pydata.org/docs/getting_started/"),
            ("Kaggle Pandas Course (Free)", "https://www.kaggle.com/learn/pandas"),
        ]
    },
    "scikit-learn": {
        "hours": 30, "level": "Intermediate",
        "resources": [
            ("Scikit-learn Official Guide (Free)", "https://scikit-learn.org/stable/user_guide.html"),
            ("Kaggle Intro to ML (Free)", "https://www.kaggle.com/learn/intro-to-machine-learning"),
        ]
    },
    "statistics": {
        "hours": 30, "level": "Beginner",
        "resources": [
            ("Khan Academy Statistics (Free)", "https://www.khanacademy.org/math/statistics-probability"),
            ("Statistics for Data Science – Coursera", "https://www.coursera.org/learn/statistics-for-data-science-python"),
        ]
    },
    "tensorflow": {
        "hours": 50, "level": "Intermediate",
        "resources": [
            ("TensorFlow Tutorials (Free)", "https://www.tensorflow.org/tutorials"),
            ("Deep Learning with TensorFlow – Coursera", "https://www.coursera.org/learn/introduction-tensorflow"),
        ]
    },
    "terraform": {
        "hours": 30, "level": "Intermediate",
        "resources": [
            ("Terraform Official Tutorials (Free)", "https://developer.hashicorp.com/terraform/tutorials"),
            ("Terraform – KodeKloud", "https://kodekloud.com/courses/terraform-for-beginners/"),
        ]
    },
    "ci/cd": {
        "hours": 25, "level": "Intermediate",
        "resources": [
            ("GitHub Actions Docs (Free)", "https://docs.github.com/en/actions"),
            ("Jenkins Tutorials (Free)", "https://www.jenkins.io/doc/tutorials/"),
        ]
    },
    "linux": {
        "hours": 20, "level": "Beginner",
        "resources": [
            ("Linux Foundation Free Course", "https://training.linuxfoundation.org/training/introduction-to-linux/"),
            ("The Missing Semester – MIT (Free)", "https://missing.csail.mit.edu/"),
        ]
    },
    "fastapi": {
        "hours": 15, "level": "Intermediate",
        "resources": [
            ("FastAPI Official Docs (Free)", "https://fastapi.tiangolo.com/tutorial/"),
        ]
    },
    "postgresql": {
        "hours": 20, "level": "Beginner",
        "resources": [
            ("PostgreSQL Tutorial (Free)", "https://www.postgresqltutorial.com/"),
            ("PostgreSQL Official Docs", "https://www.postgresql.org/docs/"),
        ]
    },
    "llm": {
        "hours": 60, "level": "Advanced",
        "resources": [
            ("Hugging Face LLM Course (Free)", "https://huggingface.co/learn/nlp-course/"),
            ("LLM Bootcamp – Full Stack Deep Learning (Free)", "https://fullstackdeeplearning.com/llm-bootcamp/"),
        ]
    },
    "generative ai": {
        "hours": 40, "level": "Advanced",
        "resources": [
            ("Google Generative AI Learning Path (Free)", "https://cloud.google.com/learn/training/machinelearning-ai"),
            ("DeepLearning.AI Short Courses (Free)", "https://www.deeplearning.ai/short-courses/"),
        ]
    },
    "spark": {
        "hours": 40, "level": "Advanced",
        "resources": [
            ("Apache Spark Official Docs (Free)", "https://spark.apache.org/docs/latest/"),
            ("Spark & Python – Udemy", "https://www.udemy.com/course/spark-and-python-for-big-data-with-pyspark/"),
        ]
    },
    "tableau": {
        "hours": 20, "level": "Beginner",
        "resources": [
            ("Tableau Public Training (Free)", "https://www.tableau.com/learn/training/elearning"),
            ("Kaggle Data Visualization (Free)", "https://www.kaggle.com/learn/data-visualization"),
        ]
    },
}

# Default resource for skills not in the database
DEFAULT_RESOURCE = {
    "hours": 20, "level": "Intermediate",
    "resources": [
        ("Google Search", "https://www.google.com"),
        ("YouTube Tutorials", "https://www.youtube.com"),
    ]
}

PHASE_MAP = {
    "Beginner":     "Phase 1 — Foundation",
    "Intermediate": "Phase 2 — Core Skills",
    "Advanced":     "Phase 3 — Advanced Mastery",
}


def generate_roadmap(role: str, candidate_skills: list) -> tuple:
    """
    Generate a rich learning roadmap for missing skills.
    Returns: (missing_skills list, roadmap list of rich dicts)
    """
    required = JOB_ROLE_SKILLS.get(role, [])
    missing = [s for s in required if s not in candidate_skills]

    roadmap = []
    for skill in missing:
        info = SKILL_RESOURCES.get(skill, DEFAULT_RESOURCE)
        phase = PHASE_MAP.get(info["level"], "Phase 2 — Core Skills")

        # Format resource links as readable strings for PDF / UI
        resource_lines = [f"{name} → {url}" for name, url in info["resources"]]

        roadmap.append({
            "skill":     skill.title(),
            "level":     info["level"],
            "phase":     phase,
            "hours":     info["hours"],
            "resources": resource_lines,
            # Plain text summary for PDF generation
            "summary":   f"Learn {skill.title()} ({info['level']}, ~{info['hours']}h) — " + " | ".join(name for name, _ in info["resources"]),
        })

    # Sort by phase: Foundation first, then Core, then Advanced
    phase_order = {"Phase 1 — Foundation": 0, "Phase 2 — Core Skills": 1, "Phase 3 — Advanced Mastery": 2}
    roadmap.sort(key=lambda x: phase_order.get(x["phase"], 1))

    return missing, roadmap
