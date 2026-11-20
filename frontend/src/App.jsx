import { useState, useEffect } from "react";
import axios from "axios";

export default function App() {
  const [message, setMessage] = useState("Connecting...");

  useEffect(() => {
    axios
      .get("http://127.0.0.1:8000/")
      .then((res) => setMessage(res.data.message))
      .catch(() => setMessage("Backend not connected"));
  }, []);

  return (
    <div style={{ maxWidth: 700, margin: "40px auto", fontFamily: "sans-serif" }}>
      <h1>AI-Based Resume Analyzer</h1>
      <p>Status: {message}</p>
    </div>
  );
}