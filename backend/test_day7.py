import os
from parser import read_pdf
from skill_extractor import extract_skills
from jd_analyzer import analyze_jd
from matcher import skill_gap
from skill_categories import categorize

# ---- Test 1: sample resume vs sample job description ----
sample_resume = """DHRUV KHATRI

SKILLS
Python, Flask, SQL, Git, HTML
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

resume_skills = extract_skills(sample_resume)["all"]
jd = analyze_jd(sample_jd)
gap = skill_gap(resume_skills, jd["required"], jd["preferred"])

print("SAMPLE TEST")
print("Resume skills     :", resume_skills)
print("JD required       :", jd["required"])
print("JD preferred      :", jd["preferred"])
print("Match percent     :", gap["match_percent"])
print("Matched required  :", gap["matched_required"])
print("Missing required  :", gap["missing_required"])
print("Missing preferred :", gap["missing_preferred"])
print("Extra skills      :", gap["extra_skills"])
print("Categories        :", categorize(resume_skills))
print("=" * 60)

# ---- Test 2: every resume against every job description ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
resume_folder = os.path.join(BASE_DIR, "data", "sample_resumes")
jd_folder = os.path.join(BASE_DIR, "data", "job_descriptions")

resumes = {}
for name in sorted(os.listdir(resume_folder)):
    if name.lower().endswith(".pdf"):
        resumes[name] = extract_skills(read_pdf(os.path.join(resume_folder, name)))["all"]

jds = {}
for name in sorted(os.listdir(jd_folder)):
    if name.lower().endswith(".txt"):
        with open(os.path.join(jd_folder, name), encoding="utf-8", errors="ignore") as f:
            jds[name] = analyze_jd(f.read())

print("MATCH PERCENT (rows = resumes, columns = job descriptions)")
print(" " * 24 + "".join(f"{jd_name[:10]:>12}" for jd_name in jds))
for r_name, r_skills in resumes.items():
    row = f"{r_name[:22]:24}"
    for jd_name, jd_data in jds.items():
        g = skill_gap(r_skills, jd_data["required"], jd_data["preferred"])
        row += f"{g['match_percent']:>12}"
    print(row)