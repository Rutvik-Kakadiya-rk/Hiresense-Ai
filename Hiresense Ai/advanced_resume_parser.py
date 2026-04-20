"""
advanced_resume_parser.py — Core NLP & OCR Resume Parser
Fixes:
  - Bare except blocks replaced with proper Exception handling + logging
  - Experience estimation now detects date ranges like "2019-2023", "Jan 2020 to Dec 2022"
  - spaCy model load uses proper fallback without os.system()
"""

import spacy
import re
import io
import logging

logger = logging.getLogger(__name__)

# ── Load spaCy model ───────────────────────────────────────────────────────────
def _load_nlp():
    for model_name in ("en_core_web_sm", "en_core_web_md"):
        try:
            return spacy.load(model_name)
        except OSError:
            continue
    logger.warning("No spaCy model found. Using blank English model. Run: python -m spacy download en_core_web_sm")
    return spacy.blank("en")

nlp = _load_nlp()


# ── Text Extraction ────────────────────────────────────────────────────────────
def extract_text(file) -> str:
    """
    Extract text from PDF, DOCX, or image resumes.
    Supports scanned PDFs via OCR fallback.
    """
    filename = file.name.lower()
    text = ""

    # ── PDF ──
    if filename.endswith(".pdf"):
        # Try pdfplumber first (better than PyPDF2 for complex layouts)
        try:
            import pdfplumber
            file.seek(0)
            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.warning(f"pdfplumber failed: {e}. Trying PyPDF2...")

        # Fallback to PyPDF2
        if not text.strip():
            try:
                import PyPDF2
                file.seek(0)
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            except Exception as e:
                logger.warning(f"PyPDF2 failed: {e}")

        # OCR fallback for scanned PDFs
        if not text.strip():
            try:
                import pytesseract
                from pdf2image import convert_from_bytes
                from PIL import Image
                file.seek(0)
                images = convert_from_bytes(file.read())
                for img in images:
                    text += pytesseract.image_to_string(img) + "\n"
            except Exception as e:
                logger.error(f"OCR fallback failed: {e}")

        return text.strip()

    # ── DOCX ──
    if filename.endswith(".docx"):
        try:
            from docx import Document
            file.seek(0)
            doc = Document(io.BytesIO(file.read()))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            # Also extract from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            paragraphs.append(cell.text.strip())
            return "\n".join(paragraphs)
        except Exception as e:
            logger.error(f"DOCX extraction failed: {e}")
            return ""

    # ── Image (OCR) ──
    if filename.endswith((".png", ".jpg", ".jpeg")):
        try:
            import pytesseract
            from PIL import Image
            image = Image.open(file)
            return pytesseract.image_to_string(image)
        except Exception as e:
            logger.error(f"Image OCR failed: {e}")
            return ""

    return ""


# ── Section Detection ──────────────────────────────────────────────────────────
def detect_sections(text: str) -> dict:
    """
    Detect resume sections (skills, experience, education) using NLP.
    """
    try:
        doc = nlp(text.lower())
    except Exception as e:
        logger.error(f"spaCy processing failed: {e}")
        return {"skills": [], "experience": [], "education": []}

    sections = {"skills": [], "experience": [], "education": []}
    current_section = None

    SECTION_HEADERS = {
        "skills":     ["skills", "technical skills", "key skills", "core competencies", "technologies"],
        "experience": ["experience", "work experience", "employment", "professional experience", "work history"],
        "education":  ["education", "qualification", "academic", "academics", "educational background"],
    }

    for sent in doc.sents:
        line = sent.text.strip()
        if not line:
            continue

        matched_section = None
        for sec, keywords in SECTION_HEADERS.items():
            if any(kw in line for kw in keywords):
                matched_section = sec
                break

        if matched_section:
            current_section = matched_section
            continue

        if current_section and line:
            sections[current_section].append(line)

    return sections


# ── Contact Info Extraction ────────────────────────────────────────────────────
def extract_contact_info(text: str) -> dict:
    """
    Extract Name, Email, and Phone using regex + spaCy NER.
    """
    name  = "Not Found"
    email = "Not Found"
    phone = "Not Found"

    # Email
    try:
        email_pattern = r"[a-zA-Z0-9+_.\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
        emails = re.findall(email_pattern, text)
        if emails:
            email = emails[0]
    except Exception as e:
        logger.warning(f"Email extraction failed: {e}")

    # Phone — supports +91, (123) 456-7890, 10-digit, international
    try:
        phone_pattern = r"(?:\+?\d{1,3}[\-.\s]?)?(?:\(?\d{3}\)?[\-.\s]?)?\d{3}[\-.\s]?\d{4,6}"
        phones = re.findall(phone_pattern, text)
        for p in phones:
            digits = re.sub(r"\D", "", p)
            if 10 <= len(digits) <= 13:
                phone = p.strip()
                break
    except Exception as e:
        logger.warning(f"Phone extraction failed: {e}")

    # Name — heuristic + spaCy fallback
    try:
        exclude_keywords = [
            "resume", "curriculum", "vitae", "cv", "page", "contact", "email",
            "phone", "mobile", "address", "location", "linkedin", "github",
            "experience", "summary", "profile", "education", "skills",
            "about", "objective", "professional", "technical", "key",
            "languages", "interests", "projects", "certifications", "hobbies",
        ]

        email_username = email.split("@")[0].lower() if email != "Not Found" else ""
        email_parts = [p for p in re.split(r"[^a-z]", email_username) if len(p) > 2]

        lines = [l.strip() for l in text.split("\n") if l.strip()]
        potential_names = []

        for line in lines[:15]:
            lower_line = line.lower()
            if any(c in line for c in ["@", "http", "www", "|", "/"]):
                continue
            if any(re.search(r"\b" + re.escape(k) + r"\b", lower_line) for k in exclude_keywords):
                continue
            word_count = len(line.split())
            if not (2 <= word_count <= 4):
                continue
            if any(char.isdigit() for char in line):
                continue
            words = line.split()
            if all(w[0].isupper() or w.isupper() for w in words if w):
                match_score = sum(1 for p in email_parts if p in lower_line)
                potential_names.append((line, match_score))

        if potential_names:
            potential_names.sort(key=lambda x: x[1], reverse=True)
            name = potential_names[0][0]

        # spaCy NER fallback
        if name == "Not Found":
            doc = nlp(text[:800])
            for ent in doc.ents:
                if ent.label_ == "PERSON" and 2 <= len(ent.text.split()) <= 4:
                    if not any(k in ent.text.lower() for k in exclude_keywords):
                        name = ent.text.title()
                        break
    except Exception as e:
        logger.error(f"Name extraction failed: {e}")

    return {"name": name, "email": email, "phone": phone}


# ── Experience Level Estimation ────────────────────────────────────────────────
def estimate_experience_level(experience_text: str) -> str:
    """
    Estimate experience level from the experience section text.
    Fix: Now detects date ranges like "2019-2023", "Jan 2020 to Dec 2022",
         "2020 - Present" in addition to explicit "X years" mentions.
    """
    text = experience_text.lower()
    total_years = 0.0

    # 1. Explicit "X years experience" mentions
    explicit_patterns = [
        r"(\d+)\+?\s*years?\s+(?:of\s+)?experience",
        r"(\d+)\+?\s*yrs?\s+(?:of\s+)?experience",
        r"experience\s+of\s+(\d+)\+?\s*years?",
    ]
    for pat in explicit_patterns:
        match = re.search(pat, text)
        if match:
            try:
                total_years = max(total_years, float(match.group(1)))
            except ValueError:
                pass

    # 2. Date range detection: "2019 – 2023", "2020 - Present", "Jan 2019 to Mar 2023"
    if total_years == 0:
        date_range_patterns = [
            r"(\d{4})\s*[–\-to]+\s*(present|current|now|\d{4})",
            r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*(\d{4})\s*[–\-to]+\s*(?:(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*)?(\d{4}|present|current)",
        ]
        current_year = 2024
        for pat in date_range_patterns:
            matches = re.findall(pat, text)
            for m in matches:
                try:
                    start_year = int(m[0]) if m[0].isdigit() else int(m[1])
                    end_raw = m[-1]
                    end_year = current_year if end_raw in ("present", "current", "now", "") else int(end_raw)
                    diff = end_year - start_year
                    if 0 < diff < 40:
                        total_years += diff
                except (ValueError, IndexError):
                    pass

    # 3. Keyword-based level detection
    if "intern" in text and total_years < 1:
        return "Fresher / Intern (0–1 Years)"

    # 4. Map years to level
    if total_years >= 8:
        return "Senior Level (8+ Years)"
    elif total_years >= 5:
        return "Senior Level (5–8 Years)"
    elif total_years >= 3:
        return "Mid Level (3–5 Years)"
    elif total_years >= 1:
        return "Junior Level (1–3 Years)"
    elif total_years > 0:
        return "Fresher / Intern (0–1 Years)"

    # 5. Role keyword fallback
    if any(x in text for x in ["senior", "lead", "manager", "architect", "director", "head of"]):
        return "Senior Level (5+ Years)"
    if any(x in text for x in ["mid", "associate", "engineer ii"]):
        return "Mid Level (3–5 Years)"
    if any(x in text for x in ["junior", "jr.", "trainee", "intern", "fresher", "graduate"]):
        return "Fresher / Intern (0–1 Years)"

    return "Experience Not Clearly Mentioned"
