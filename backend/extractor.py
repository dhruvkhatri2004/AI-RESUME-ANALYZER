import re
import spacy

nlp = spacy.load("en_core_web_sm")

# ---------- Section headings ----------
SECTION_HEADINGS = {
    "summary": ["summary", "objective", "career objective", "profile",
                "professional summary", "about me"],
    "education": ["education", "academic qualification", "academic qualifications",
                  "academics", "educational qualification",
                  "educational qualifications", "education details"],
    "skills": ["skills", "technical skills", "key skills", "core competencies",
               "skills summary", "technical proficiency", "it skills"],
    "projects": ["projects", "academic projects", "personal projects",
                 "project work", "key projects"],
    "experience": ["experience", "work experience", "professional experience",
                   "internship", "internships", "internship experience",
                   "work history", "employment history"],
    "certifications": ["certifications", "certificates", "courses",
                       "certifications and courses"],
    "achievements": ["achievements", "awards", "accomplishments",
                     "awards and achievements", "honors"],
}

HEADING_LOOKUP = {}
for key, names in SECTION_HEADINGS.items():
    for n in names:
        HEADING_LOOKUP[n] = key


def detect_heading(line):
    """Returns the section name if the line is a heading, else None."""
    cleaned = re.sub(r"[^a-z& ]", "", line.lower()).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return HEADING_LOOKUP.get(cleaned)


# ---------- Contact details ----------
def extract_email(text):
    match = re.findall(r"[\w\.-]+@[\w\.-]+\.\w+", text)
    return match[0] if match else None


def extract_phone(text):
    match = re.findall(r"(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}", text)
    return match[0].strip() if match else None


def extract_links(text):
    linkedin = re.findall(r"(?:https?://)?(?:www\.)?linkedin\.com/[^\s,|]+", text, re.I)
    github = re.findall(r"(?:https?://)?(?:www\.)?github\.com/[^\s,|]+", text, re.I)
    return {
        "linkedin": linkedin[0] if linkedin else None,
        "github": github[0] if github else None,
    }


def extract_name(text):
    """Looks at the first few lines for a 2-4 word line with only letters."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    for line in lines[:6]:
        low = line.lower()
        if "@" in line or any(ch.isdigit() for ch in line):
            continue
        if "http" in low or "linkedin" in low or "github" in low:
            continue
        if detect_heading(line):
            continue
        words = line.split()
        if 2 <= len(words) <= 4 and all(re.fullmatch(r"[A-Za-z.'-]+", w) for w in words):
            return line.title() if line.isupper() else line
    # fallback: let spaCy find a PERSON name
    doc = nlp(text[:500])
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    return None


# ---------- Sections ----------
def extract_sections(text):
    """Splits the resume into sections using heading lines."""
    sections = {"header": []}
    current = "header"
    for line in text.splitlines():
        key = detect_heading(line)
        if key:
            current = key
            sections.setdefault(current, [])
        else:
            sections[current].append(line.strip())
    result = {}
    for key, lines in sections.items():
        content = "\n".join(l for l in lines if l).strip()
        if content:
            result[key] = content
    return result


# ---------- Education ----------
DEGREE_PATTERNS = [
    r"b\.?\s?tech", r"m\.?\s?tech", r"b\.e", r"m\.e",
    r"b\.?\s?sc", r"m\.?\s?sc", r"bca", r"mca", r"mba",
    r"b\.?\s?com", r"ph\.?\s?d", r"diploma",
    r"bachelor of [a-z ]+", r"master of [a-z ]+",
    r"higher secondary", r"hsc", r"ssc", r"12th", r"10th",
]


def extract_education(text, sections=None):
    source = text
    if sections and "education" in sections:
        source = sections["education"]
    low = source.lower()

    degrees = []
    for pattern in DEGREE_PATTERNS:
        for m in re.finditer(r"(?<![a-z])" + pattern + r"(?![a-z])", low):
            value = m.group(0).strip()
            if value not in degrees:
                degrees.append(value)

    cgpa = re.search(r"(?:cgpa|gpa)\s*[:\-]?\s*(\d{1,2}(?:\.\d{1,2})?)", low)
    percentages = re.findall(r"(\d{2}(?:\.\d+)?)\s*%", low)

    return {
        "degrees": degrees,
        "cgpa": cgpa.group(1) if cgpa else None,
        "percentages": percentages,
    }


# ---------- Everything together ----------
def extract_all(text):
    sections = extract_sections(text)
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "links": extract_links(text),
        "sections_found": list(sections.keys()),
        "education": extract_education(text, sections),
    }