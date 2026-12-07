import json
import os
from parser import read_pdf
from skill_extractor import extract_skills

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
truth_file = os.path.join(BASE_DIR, "data", "ground_truth.json")
resume_folder = os.path.join(BASE_DIR, "data", "sample_resumes")

if not os.path.isfile(truth_file):
    print("Create data/ground_truth.json first (see the Day 13 steps).")
    raise SystemExit

with open(truth_file, encoding="utf-8") as f:
    truth = json.load(f)

total_tp = total_fp = total_fn = 0
print(f"{'Resume':28}{'Precision':>10}{'Recall':>10}{'F1':>8}")
print("-" * 56)

for name, true_list in truth.items():
    path = os.path.join(resume_folder, name)
    if not os.path.isfile(path):
        print("File not found:", name)
        continue

    predicted = set(extract_skills(read_pdf(path))["all"])
    actual = {s.strip().lower() for s in true_list}

    tp = len(predicted & actual)
    fp = len(predicted - actual)
    fn = len(actual - predicted)

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0

    print(f"{name:28}{precision:>10.2f}{recall:>10.2f}{f1:>8.2f}")
    print("   wrongly found:", sorted(predicted - actual))
    print("   missed       :", sorted(actual - predicted))

    total_tp += tp
    total_fp += fp
    total_fn += fn

precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) else 0.0
recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) else 0.0
f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0

print("-" * 56)
print(f"{'OVERALL':28}{precision:>10.2f}{recall:>10.2f}{f1:>8.2f}")