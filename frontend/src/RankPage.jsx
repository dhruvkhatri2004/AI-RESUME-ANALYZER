import { useState } from "react";
import axios from "axios";

const API_URL = "http://127.0.0.1:8000";
const MAX_FILES = 10;

function scoreColor(score) {
  if (score >= 80) return "#16a34a";
  if (score >= 60) return "#2563eb";
  if (score >= 40) return "#d97706";
  return "#dc2626";
}

export default function RankPage() {
  const [files, setFiles] = useState([]);
  const [jd, setJd] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const handleFiles = (e) => {
    const chosen = Array.from(e.target.files);
    if (chosen.length > MAX_FILES) {
      setError(`Please choose at most ${MAX_FILES} resumes.`);
      return;
    }
    setError("");
    setFiles(chosen);
    setResult(null);
  };

  const handleRank = async () => {
    setError("");
    if (files.length === 0) {
      setError("Please choose at least one PDF resume.");
      return;
    }
    if (jd.trim().length < 30) {
      setError("Please paste a longer job description (at least a few lines).");
      return;
    }

    const form = new FormData();
    files.forEach((f) => form.append("resumes", f));
    form.append("job_description", jd);

    setLoading(true);
    setResult(null);
    try {
      const res = await axios.post(`${API_URL}/rank`, form);
      setResult(res.data);
    } catch (err) {
      const detail = err.response?.data?.detail;
      if (typeof detail === "string") {
        setError(detail);
      } else if (err.response) {
        setError("The server could not process this request. Please check your inputs.");
      } else {
        setError("Cannot connect to the backend. Make sure the server is running on " + API_URL);
      }
    } finally {
      setLoading(false);
    }
  };

  const downloadCsv = () => {
    const rows = [
      ["Rank", "File", "Name", "Email", "Final score", "Grade", "Skill match", "Missing required skills"],
    ];
    result.ranked.forEach((r) =>
      rows.push([
        r.rank,
        r.file_name,
        r.name || "",
        r.email || "",
        r.final_score,
        r.grade,
        r.skill_match,
        r.missing_required.join("; "),
      ])
    );
    const csv = rows
      .map((row) => row.map((cell) => `"${String(cell).replace(/"/g, '""')}"`).join(","))
      .join("\n");

    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "ranking.csv";
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="container">
      <div className="header">
        <h1>Recruiter Mode</h1>
        <p>Upload several resumes and one job description to rank the candidates.</p>
      </div>

      <div className="card">
        <div className="field">
          <label htmlFor="resumes">1. Choose resumes (PDF, up to {MAX_FILES})</label>
          <input
            id="resumes"
            type="file"
            accept=".pdf,application/pdf"
            multiple
            onChange={handleFiles}
          />
          {files.length > 0 && (
            <ul className="file-list">
              {files.map((f) => (
                <li key={f.name}>{f.name}</li>
              ))}
            </ul>
          )}
        </div>

        <div className="field">
          <label htmlFor="rank-jd">2. Paste job description</label>
          <textarea
            id="rank-jd"
            placeholder="Paste the full job description here..."
            value={jd}
            onChange={(e) => setJd(e.target.value)}
          />
        </div>

        <div className="buttons">
          <button className="btn-primary" onClick={handleRank} disabled={loading}>
            {loading ? "Ranking..." : "Rank candidates"}
          </button>
        </div>
      </div>

      {error && <div className="error">{error}</div>}

      {loading && (
        <div className="loading">
          <div className="spinner" />
          Analyzing all resumes. This can take up to a minute...
        </div>
      )}

      {result && (
        <>
          <div className="card">
            <h2>
              Ranking ({result.ranked.length} of {result.total} resumes analyzed)
            </h2>

            {result.ranked.length === 0 ? (
              <p className="muted">No resume could be analyzed.</p>
            ) : (
              <div className="rank-table-wrap">
                <table className="rank-table">
                  <thead>
                    <tr>
                      <th>Rank</th>
                      <th>Candidate</th>
                      <th>Score</th>
                      <th>Skill match</th>
                      <th>Missing required skills</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.ranked.map((r) => (
                      <tr key={r.file_name}>
                        <td>
                          <strong>#{r.rank}</strong>
                        </td>
                        <td>
                          <strong>{r.name || "Name not found"}</strong>
                          <div className="muted">{r.file_name}</div>
                          {r.email && <div className="muted">{r.email}</div>}
                        </td>
                        <td>
                          <strong style={{ color: scoreColor(r.final_score) }}>
                            {r.final_score}
                          </strong>
                          <div className="muted">{r.grade}</div>
                        </td>
                        <td>{r.skill_match}%</td>
                        <td>
                          {r.missing_required.length === 0 ? (
                            <span className="muted">None</span>
                          ) : (
                            <div className="chips">
                              {r.missing_required.map((s) => (
                                <span key={s} className="chip bad">
                                  {s}
                                </span>
                              ))}
                            </div>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {result.ranked.length > 0 && (
              <div className="buttons" style={{ marginTop: 16 }}>
                <button className="btn-secondary" onClick={downloadCsv}>
                  Download ranking (CSV)
                </button>
              </div>
            )}
          </div>

          {result.failed.length > 0 && (
            <div className="warning">
              <p>
                <strong>Some files could not be analyzed:</strong>
              </p>
              {result.failed.map((f) => (
                <p key={f.file_name}>
                  {f.file_name}: {f.reason}
                </p>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}