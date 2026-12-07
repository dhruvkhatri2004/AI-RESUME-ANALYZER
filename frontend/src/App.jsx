import { useEffect, useRef, useState } from "react";
import axios from "axios";
import "./App.css";
import DropZone from "./DropZone";

const API_URL = "http://127.0.0.1:8000";

const SAMPLE_JD = `Python Developer
Requirements:
- Strong knowledge of Python and Flask
- Experience with SQL, MySQL and REST APIs
- Familiar with Git and Docker
Nice to have:
- AWS
- Machine Learning`;

function scoreColor(score) {
  if (score >= 80) return "#16a34a";
  if (score >= 60) return "#2563eb";
  if (score >= 40) return "#d97706";
  return "#dc2626";
}

function Chips({ items, type }) {
  if (!items || items.length === 0) {
    return <p className="muted">None</p>;
  }
  return (
    <div className="chips">
      {items.map((item) => (
        <span key={item} className={`chip ${type}`}>
          {item}
        </span>
      ))}
    </div>
  );
}

function Bar({ label, value }) {
  return (
    <div className="bar-row">
      <div className="bar-label">
        <span>{label}</span>
        <span>{value}%</span>
      </div>
      <div className="bar-track">
        <div className="bar-fill" style={{ width: `${Math.min(value, 100)}%` }} />
      </div>
    </div>
  );
}

export default function App() {
  const [file, setFile] = useState(null);
  const [jd, setJd] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const resultRef = useRef(null);

  useEffect(() => {
    if (result && resultRef.current) {
      resultRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [result]);

  const handleAnalyze = async () => {
    setError("");

    if (!file) {
      setError("Please choose a PDF resume.");
      return;
    }
    if (jd.trim().length < 30) {
      setError("Please paste a longer job description (at least a few lines).");
      return;
    }

    const form = new FormData();
    form.append("resume", file);
    form.append("job_description", jd);

    setLoading(true);
    setResult(null);
    try {
      const res = await axios.post(`${API_URL}/analyze`, form);
      setResult(res.data);
    } catch (err) {
      const detail = err.response?.data?.detail;
      if (typeof detail === "string") {
        setError(detail);
      } else if (err.response) {
        setError("The server could not process this request. Please check your inputs.");
      } else {
        setError(
          "Cannot connect to the backend. Make sure the server is running on " + API_URL
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setJd("");
    setError("");
    setResult(null);
  };

  const handleDownload = () => {
    const blob = new Blob([JSON.stringify(result, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "resume-analysis.json";
    link.click();
    URL.revokeObjectURL(url);
  };

  const color = result ? scoreColor(result.final_score) : "#2563eb";
  const candidate = result?.candidate;

  return (
    <div className="container">
      <div className="header">
        <h1>AI-Based Resume Analyzer</h1>
        <p>Upload your resume, paste a job description, and see how well they match.</p>
      </div>

      <div className="card no-print">
        <div className="field">
          <label>1. Upload resume (PDF)</label>
          <DropZone file={file} onFile={setFile} onError={setError} />
        </div>

        <div className="field">
          <label htmlFor="jd">2. Paste job description</label>
          <textarea
            id="jd"
            placeholder="Paste the full job description here..."
            value={jd}
            onChange={(e) => setJd(e.target.value)}
          />
        </div>

        <div className="buttons">
          <button className="btn-primary" onClick={handleAnalyze} disabled={loading}>
            {loading ? "Analyzing..." : "Analyze"}
          </button>
          <button className="btn-secondary" onClick={() => setJd(SAMPLE_JD)} disabled={loading}>
            Use sample job description
          </button>
          <button className="btn-secondary" onClick={handleReset} disabled={loading}>
            Reset
          </button>
        </div>
      </div>

      {error && <div className="error no-print">{error}</div>}

      {loading && (
        <div className="loading no-print">
          <div className="spinner" />
          Analyzing your resume. This can take a few seconds...
        </div>
      )}

      {result && (
        <>
          <div ref={resultRef} />

          {result.warnings && result.warnings.length > 0 && (
            <div className="warning">
              {result.warnings.map((w, i) => (
                <p key={i}>{w}</p>
              ))}
            </div>
          )}

          <div className="card">
            <div className="score-section">
              <div
                className="score-circle"
                style={{ "--pct": result.final_score, "--color": color }}
              >
                <div className="score-inner">
                  <div className="score-number" style={{ color }}>
                    {Math.round(result.final_score)}
                  </div>
                  <div className="score-out-of">out of 100</div>
                </div>
              </div>

              <div className="score-text">
                <h2 style={{ color }}>{result.grade}</h2>
                <p>{result.file_name}</p>
              </div>

              <div className="score-bars">
                <Bar label="Skill match" value={result.score_breakdown.skill_match} />
                <Bar
                  label="Text similarity"
                  value={result.score_breakdown.text_similarity_scaled}
                />
                <Bar label="Resume completeness" value={result.score_breakdown.completeness} />
                <Bar label="Length and format" value={result.score_breakdown.length_format} />
              </div>
            </div>

            <div className="buttons no-print" style={{ marginTop: 16 }}>
              <button className="btn-secondary" onClick={handleDownload}>
                Download report (JSON)
              </button>
              <button className="btn-secondary" onClick={() => window.print()}>
                Print / Save as PDF
              </button>
            </div>
          </div>

          <div className="card">
            <h2>Skill comparison</h2>
            <h3>Matched skills</h3>
            <Chips items={result.matched_skills} type="good" />
            <h3>Missing required skills</h3>
            <Chips items={result.missing_required_skills} type="bad" />
            <h3>Missing nice-to-have skills</h3>
            <Chips items={result.missing_preferred_skills} type="warn" />
          </div>

          <div className="card">
            <h2>Suggestions to improve</h2>
            <ul className="suggestions">
              {result.suggestions.map((tip, i) => (
                <li key={i}>{tip}</li>
              ))}
            </ul>
          </div>

          <div className="card">
            <h2>Candidate details</h2>
            <div className="info-grid">
              <div className="info-item">
                <span>Name</span>
                <strong>{candidate.name || "Not found"}</strong>
              </div>
              <div className="info-item">
                <span>Email</span>
                <strong>{candidate.email || "Not found"}</strong>
              </div>
              <div className="info-item">
                <span>Phone</span>
                <strong>{candidate.phone || "Not found"}</strong>
              </div>
              <div className="info-item">
                <span>Degrees</span>
                <strong>
                  {candidate.education.degrees.length
                    ? candidate.education.degrees.join(", ")
                    : "Not found"}
                </strong>
              </div>
              <div className="info-item">
                <span>CGPA</span>
                <strong>{candidate.education.cgpa || "Not found"}</strong>
              </div>
              <div className="info-item">
                <span>Experience mentioned</span>
                <strong>
                  {candidate.experience.years_mentioned > 0
                    ? `${candidate.experience.years_mentioned} years`
                    : candidate.experience.months_mentioned > 0
                    ? `${candidate.experience.months_mentioned} months`
                    : "Not mentioned"}
                </strong>
              </div>
              <div className="info-item">
                <span>GitHub</span>
                <strong>{candidate.links.github || "Not found"}</strong>
              </div>
              <div className="info-item">
                <span>LinkedIn</span>
                <strong>{candidate.links.linkedin || "Not found"}</strong>
              </div>
            </div>
          </div>

          <div className="card">
            <h2>All skills found, by category</h2>
            {Object.keys(result.skills_by_category).length === 0 && (
              <p className="muted">No skills found in this resume.</p>
            )}
            {Object.entries(result.skills_by_category).map(([category, items]) => (
              <div key={category}>
                <h3>{category}</h3>
                <Chips items={items} type="neutral" />
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}