import os
from parser import read_pdf
from preprocess import preprocess

# Test 1: a small sample sentence
sample = """
Dhruv Khatri | dhruv@example.com | +91 9876543210
Developed 3 projects using Python, Flask and Node.js.
Experienced in C++, C#, and Machine Learning. https://github.com/dhruv
"""
cleaned, processed = preprocess(sample)
print("SAMPLE TEST")
print("Cleaned  :", cleaned)
print("Processed:", processed)
print("=" * 60)

# Test 2: a real resume PDF
folder = "data/sample_resumes"
pdfs = [f for f in sorted(os.listdir(folder)) if f.lower().endswith(".pdf")]

if pdfs:
    name = pdfs[0]
    raw = read_pdf(os.path.join(folder, name))
    cleaned, processed = preprocess(raw)
    print("RESUME:", name)
    print("Raw length      :", len(raw))
    print("Cleaned length  :", len(cleaned))
    print("Processed length:", len(processed))
    print("-" * 60)
    print("Cleaned (first 400 chars):")
    print(cleaned[:400])
    print("-" * 60)
    print("Processed (first 400 chars):")
    print(processed[:400])
else:
    print("No PDF found in", folder)
# Test 3: skill matching on cleaned text
import re

def load_skills(path="skills.txt"):
    with open(path, encoding="utf-8") as f:
        return [line.strip().lower() for line in f if line.strip()]

def find_skills(text, skills):
    found = []
    for skill in skills:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, text):
            found.append(skill)
    return found

skills = load_skills()
print("=" * 60)
print("Skills in sample:", find_skills(preprocess(sample)[0], skills))