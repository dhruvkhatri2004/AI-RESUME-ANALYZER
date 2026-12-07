import os
from parser import read_pdf
from preprocess import preprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
folder = os.path.join(BASE_DIR, "data", "sample_resumes")

if not os.path.isdir(folder):
    print("Folder not found:", folder)
else:
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith(".pdf"):
            continue
        raw = read_pdf(os.path.join(folder, name))
        cleaned, processed = preprocess(raw)
        print(f"{name:30} raw={len(raw):6}  cleaned={len(cleaned):6}  processed={len(processed):6}")