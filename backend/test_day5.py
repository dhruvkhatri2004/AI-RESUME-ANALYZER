import os
from parser import read_pdf
from extractor import extract_all

# ---- Test 1: a sample resume text ----
sample = """DHRUV KHATRI
dhruv@example.com | +91 98765 43210
linkedin.com/in/dhruvkhatri | github.com/dhruvk

EDUCATION
B.Tech in ICT, PDEU, CGPA: 8.4
HSC - 88%

TECHNICAL SKILLS
Python, Flask, SQL, Git

PROJECTS
AI Resume Analyzer
"""

print("SAMPLE TEST")
result = extract_all(sample)
for key, value in result.items():
    print(f"{key:15}: {value}")
print("=" * 60)

# ---- Test 2: all sample resumes ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
folder = os.path.join(BASE_DIR, "data", "sample_resumes")

if not os.path.isdir(folder):
    print("Folder not found:", folder)
else:
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith(".pdf"):
            continue
        text = read_pdf(os.path.join(folder, name))
        result = extract_all(text)
        print("RESUME:", name)
        for key, value in result.items():
            print(f"  {key:15}: {value}")
        print("-" * 60)