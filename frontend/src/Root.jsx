import { useState } from "react";
import App from "./App";
import RankPage from "./RankPage";
import "./App.css";

export default function Root() {
  const [tab, setTab] = useState("candidate");

  return (
    <>
      <div className="tabs no-print">
        <button
          className={tab === "candidate" ? "tab active" : "tab"}
          onClick={() => setTab("candidate")}
        >
          Candidate mode
        </button>
        <button
          className={tab === "recruiter" ? "tab active" : "tab"}
          onClick={() => setTab("recruiter")}
        >
          Recruiter mode (rank resumes)
        </button>
      </div>

      {tab === "candidate" ? <App /> : <RankPage />}
    </>
  );
}