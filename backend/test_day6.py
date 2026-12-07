import os
from parser import read_pdf
from skill_extractor import extract_skills, extract_experience

# ---- Test 1: sample text ----
sample = """DHRUV KHATRI

SKILLS
Python, JS, ReactJS, ML, C, R, MySQL, Git

PROJECTS
Built an ML project using scikit learn and Node.js.

EXPERIENCE
Interned for 6 months. 1.5 years of experience in web development.
"""

print("SAMPLE TEST")
print("Skills    :", extract_skills(sample))
print("Experience:", extract_experience(sample))
print("=" * 60)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---- Test 2: all resumes ----
resume_folder = os.path.join(BASE_DIR, "data", "sample_resumes")
if os.path.isdir(resume_folder):
    for name in sorted(os.listdir(resume_folder)):
        if not name.lower().endswith(".pdf"):
            continue
        text = read_pdf(os.path.join(resume_folder, name))
        result = extract_skills(text)
        print("RESUME:", name)
        print("  Skills (%d):" % len(result["all"]), result["all"])
        print("  Experience:", extract_experience(text))
        print("-" * 60)

# ---- Test 3: all job descriptions ----
print("=" * 60)
jd_folder = os.path.join(BASE_DIR, "data", "job_descriptions")
if os.path.isdir(jd_folder):
    for name in sorted(os.listdir(jd_folder)):
        if not name.lower().endswith(".txt"):
            continue
        with open(os.path.join(jd_folder, name), encoding="utf-8", errors="ignore") as f:
            jd_text = f.read()
        jd_skills = extract_skills(jd_text)["all"]
        print("JOB:", name)
        print("  Required skills (%d):" % len(jd_skills), jd_skills)
        print("-" * 60)