import re
import os
from parser import read_pdf


def load_skills(path="skills.txt"):
    with open(path, encoding="utf-8") as f:
        return [line.strip().lower() for line in f if line.strip()]


def find_skills(text, skills):
    text = text.lower()
    found = []
    for skill in skills:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, text):
            found.append(skill)
    return found


skills = load_skills()
print("Total skills in list:", len(skills))
print("=" * 50)

folder = "data/sample_resumes"
for name in sorted(os.listdir(folder)):
    if not name.lower().endswith(".pdf"):
        continue
    text = read_pdf(os.path.join(folder, name))
    found = find_skills(text, skills)
    print("Resume:", name)
    print("Characters extracted:", len(text))
    print("Skills found (%d):" % len(found), found)
    print("-" * 50)