import os
import re
from extractor import extract_sections

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SKILLS_FILE = os.path.join(BASE_DIR, "skills.txt")

# Short or alternative names -> the real skill name in skills.txt
ALIASES = {
    "js": "javascript",
    "reactjs": "react",
    "react.js": "react",
    "nodejs": "node.js",
    "ml": "machine learning",
    "dl": "deep learning",
    "k8s": "kubernetes",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "powerbi": "power bi",
    "restful api": "rest api",
    "restful apis": "rest api",
    "rest apis": "rest api",
    "object oriented programming": "oop",
    "object-oriented programming": "oop",
    "dsa": "data structures",
    "html5": "html",
    "css3": "css",
    "natural language processing": "nlp",
    "google cloud platform": "google cloud",
    "gcp": "google cloud",
}

# Too short to search safely in normal text. Counted only when they appear
# as a separate item in the skills section (like "Python, C, R, SQL").
CONTEXT_ONLY = {"c", "r", "go"}


def load_skills(path=SKILLS_FILE):
    skills = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            s = line.strip().lower()
            if s and s not in CONTEXT_ONLY and s not in skills:
                skills.append(s)
    return skills


def _has_word(text, word):
    pattern = r"(?<![a-z0-9])" + re.escape(word) + r"(?![a-z0-9])"
    return re.search(pattern, text) is not None


def find_skills(text, skills):
    """Returns a sorted list of skills found in the text."""
    low = text.lower()
    found = set()

    for skill in skills:
        if _has_word(low, skill):
            found.add(skill)

    for alias, real in ALIASES.items():
        if real in skills and _has_word(low, alias):
            found.add(real)

    return sorted(found)


def find_context_skills(skills_section):
    """Finds c, r, go only when listed as separate items."""
    tokens = re.split(r"[,|;/\u2022\u00b7\n]+", skills_section.lower())
    tokens = [t.strip() for t in tokens]
    return sorted(s for s in CONTEXT_ONLY if s in tokens)


def extract_skills(text):
    """Main function: skills overall and skills in the skills section."""
    skills = load_skills()
    sections = extract_sections(text)

    all_skills = find_skills(text, skills)
    skills_section = sections.get("skills", "")
    in_section = find_skills(skills_section, skills) if skills_section else []

    extra = find_context_skills(skills_section) if skills_section else []
    all_skills = sorted(set(all_skills) | set(extra))
    in_section = sorted(set(in_section) | set(extra))

    return {"all": all_skills, "in_skills_section": in_section}


def extract_experience(text):
    """Finds years or months of experience written in the text."""
    low = text.lower()

    year_values = re.findall(r"(\d{1,2}(?:\.\d)?)\s*\+?\s*(?:years?|yrs?)", low)
    years = [float(y) for y in year_values if float(y) <= 40]

    month_values = re.findall(r"(\d{1,2})\s*\+?\s*months?", low)
    months = [int(m) for m in month_values if int(m) <= 36]

    return {
        "years_mentioned": max(years) if years else 0,
        "months_mentioned": max(months) if months else 0,
        "has_internship": "intern" in low,
    }