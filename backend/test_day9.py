import os
import json
from parser import read_pdf
from analyzer import analyze

# ---- Test 1: full report for a sample resume ----
sample_resume = """DHRUV KHATRI
dhruv@example.com | +91 98765 43210
github.com/dhruvk

EDUCATION
B.Tech in ICT, PDEU, CGPA: 8.4

SKILLS
Python, Flask, SQL, Git, HTML

PROJECTS
Built a REST API using Flask and MySQL that served 50 users.
Developed a Python web app and improved speed by 30%.

EXPERIENCE
Interned for 2 months as a Python developer. Collaborated with a team of 4.
"""

sample_jd = """Python Developer
Requirements:
- Strong knowledge of Python and Flask
- Experience with SQL, MySQL and REST APIs
- Familiar with Git and Docker
Nice to have:
- AWS
- Machine Learning
"""

report = analyze(sample_resume, sample_jd)
print("SAMPLE REPORT")
print(json.dumps(report, indent=2))
print("=" * 60)

# ---- Test 2: every resume against every job description ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
resume_folder = os.path.join(BASE_DIR, "data", "sample_resumes")
jd_folder = os.path.join(BASE_DIR, "data", "job_descriptions")

resumes = {}
for name in sorted(os.listdir(resume_folder)):
    if name.lower().endswith(".pdf"):
        resumes[name] = read_pdf(os.path.join(resume_folder, name))

jds = {}
for name in sorted(os.listdir(jd_folder)):
    if name.lower().endswith(".txt"):
        with open(os.path.join(jd_folder, name), encoding="utf-8", errors="ignore") as f:
            jds[name] = f.read()

print("FINAL SCORE (rows = resumes, columns = job descriptions)")
print(" " * 24 + "".join(f"{n[:10]:>12}" for n in jds))
for r_name, r_text in resumes.items():
    row = f"{r_name[:22]:24}"
    for jd_name, jd_text in jds.items():
        row += f"{analyze(r_text, jd_text)['final_score']:>12}"
    print(row)