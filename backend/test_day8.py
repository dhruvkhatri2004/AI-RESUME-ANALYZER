import os
from parser import read_pdf
from preprocess import preprocess
from matcher import text_similarity, tfidf_similarity

# ---- Test 1: sample texts ----
python_resume = """DHRUV KHATRI
SKILLS: Python, Flask, SQL, Git
PROJECTS: Built a REST API using Flask and MySQL. Developed a Python web app.
"""

python_jd = """Python Developer
We need a developer with strong Python and Flask knowledge.
Experience with SQL databases and REST APIs is required.
"""

java_jd = """Java Developer
We need a developer with strong Java and Spring Boot knowledge.
Experience with Oracle databases and microservices is required.
"""

print("SAMPLE TEST")
print("Python resume vs Python JD:", text_similarity(python_resume, python_jd))
print("Python resume vs Java JD  :", text_similarity(python_resume, java_jd))
print("=" * 60)

# ---- Test 2: all resumes vs all job descriptions ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
resume_folder = os.path.join(BASE_DIR, "data", "sample_resumes")
jd_folder = os.path.join(BASE_DIR, "data", "job_descriptions")

resumes = {}
for name in sorted(os.listdir(resume_folder)):
    if name.lower().endswith(".pdf"):
        resumes[name] = preprocess(read_pdf(os.path.join(resume_folder, name)))[1]

jds = {}
for name in sorted(os.listdir(jd_folder)):
    if name.lower().endswith(".txt"):
        with open(os.path.join(jd_folder, name), encoding="utf-8", errors="ignore") as f:
            jds[name] = preprocess(f.read())[1]

corpus = list(resumes.values()) + list(jds.values())

print("TEXT SIMILARITY % (rows = resumes, columns = job descriptions)")
print(" " * 24 + "".join(f"{n[:10]:>12}" for n in jds))
for r_name, r_text in resumes.items():
    row = f"{r_name[:22]:24}"
    for jd_name, jd_text in jds.items():
        row += f"{tfidf_similarity(r_text, jd_text, corpus):>12}"
    print(row)