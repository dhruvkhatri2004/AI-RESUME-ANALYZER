import io

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from analyzer import analyze
from parser import read_pdf

MAX_FILE_SIZE = 5 * 1024 * 1024   # 5 MB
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