import io
from typing import List

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from analyzer import analyze
from parser import read_pdf

MAX_FILE_SIZE = 5 * 1024 * 1024   # 5 MB
MAX_RANK_FILES = 10
MIN_RESUME_CHARS = 100
MIN_JD_CHARS = 30

app = FastAPI(title="AI Resume Analyzer", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Resume Analyzer backend is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
):
    # 1. Check the file type
    filename = (resume.filename or "").lower()
    if not filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    # 2. Read the file and check its size
    data = resume.file.read()
    if len(data) == 0:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File is too large. Maximum size is 5 MB.")

    # 3. Extract the text from the PDF
    try:
        resume_text = read_pdf(io.BytesIO(data))
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not read this PDF. It may be damaged or password protected.",
        )

    if len(resume_text.strip()) < MIN_RESUME_CHARS:
        raise HTTPException(
            status_code=400,
            detail="No readable text found. The PDF may be a scanned image. "
                   "Please upload a text-based PDF.",
        )

    # 4. Check the job description
    jd_text = job_description.strip()
    if len(jd_text) < MIN_JD_CHARS:
        raise HTTPException(
            status_code=400,
            detail="Please paste a longer job description (at least a few lines).",
        )

    # 5. Run the analysis
    report = analyze(resume_text, jd_text)
    report["file_name"] = resume.filename
    return report


@app.post("/rank")
def rank_resumes(
    resumes: List[UploadFile] = File(...),
    job_description: str = Form(...),
):
    jd_text = job_description.strip()
    if len(jd_text) < MIN_JD_CHARS:
        raise HTTPException(
            status_code=400,
            detail="Please paste a longer job description (at least a few lines).",
        )
    if len(resumes) > MAX_RANK_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Please upload at most {MAX_RANK_FILES} resumes at a time.",
        )

    ranked, failed = [], []

    for upload in resumes:
        name = upload.filename or "unknown"

        if not name.lower().endswith(".pdf"):
            failed.append({"file_name": name, "reason": "Not a PDF file."})
            continue

        data = upload.file.read()
        if len(data) == 0:
            failed.append({"file_name": name, "reason": "The file is empty."})
            continue
        if len(data) > MAX_FILE_SIZE:
            failed.append({"file_name": name, "reason": "File is larger than 5 MB."})
            continue

        try:
            text = read_pdf(io.BytesIO(data))
        except Exception:
            failed.append({"file_name": name, "reason": "Could not read this PDF."})
            continue

        if len(text.strip()) < MIN_RESUME_CHARS:
            failed.append({"file_name": name, "reason": "No readable text (scanned PDF?)."})
            continue

        report = analyze(text, jd_text)
        ranked.append({
            "file_name": name,
            "name": report["candidate"]["name"],
            "email": report["candidate"]["email"],
            "final_score": report["final_score"],
            "grade": report["grade"],
            "skill_match": report["score_breakdown"]["skill_match"],
            "matched_skills": report["matched_skills"],
            "missing_required": report["missing_required_skills"],
        })

    ranked.sort(key=lambda item: item["final_score"], reverse=True)
    for position, item in enumerate(ranked, start=1):
        item["rank"] = position

    return {"ranked": ranked, "failed": failed, "total": len(resumes)}