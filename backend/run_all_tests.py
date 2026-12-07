import csv
import os
from parser import read_pdf
from analyzer import analyze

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

rows = []
for r_name, r_text in resumes.items():
    for jd_name, jd_text in jds.items():
        report = analyze(r_text, jd_text)
        b = report["score_breakdown"]
        rows.append([
            r_name,
            jd_name,
            report["final_score"],
            report["grade"],
            b["skill_match"],
            b["text_similarity_raw"],
            b["completeness"],
            b["length_format"],
            len(report["matched_skills"]),
            len(report["missing_required_skills"]),
        ])

output = os.path.join(BASE_DIR, "test_results.csv")
with open(output, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "resume", "job_description", "final_score", "grade", "skill_match",
        "text_similarity_raw", "completeness", "length_format",
        "matched_skills", "missing_required",
    ])
    writer.writerows(rows)

print("Saved", len(rows), "results to", output)
print()
print("BEST JOB DESCRIPTION FOR EACH RESUME")
for r_name in resumes:
    mine = [row for row in rows if row[0] == r_name]
    best = max(mine, key=lambda row: row[2])
    print(f"{r_name:28} -> {best[1]:32} score {best[2]}")