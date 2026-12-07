import { useRef, useState } from "react";

const MAX_SIZE = 5 * 1024 * 1024; // 5 MB

export default function DropZone({ file, onFile, onError }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  const accept = (selected) => {
    if (!selected) return;
    if (!selected.name.toLowerCase().endsWith(".pdf")) {
      onError("Please upload a PDF file.");
      return;
    }
    if (selected.size > MAX_SIZE) {
      onError("File is too large. Maximum size is 5 MB.");
      return;
    }
    onError("");
    onFile(selected);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    accept(e.dataTransfer.files[0]);
  };

  return (
    <div
      className={`dropzone ${dragging ? "dragging" : ""} ${file ? "has-file" : ""}`}
      onClick={() => inputRef.current.click()}
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,application/pdf"
        hidden
        onChange={(e) => {
          accept(e.target.files[0]);
          e.target.value = "";
        }}
      />

      {file ? (
        <div className="file-info">
          <div>
            <strong>{file.name}</strong>
            <div className="file-size">{(file.size / 1024).toFixed(0)} KB</div>
          </div>
          <button
            type="button"
            className="btn-secondary"
            onClick={(e) => {
              e.stopPropagation();
              onFile(null);
            }}
          >
            Remove
          </button>
        </div>
      ) : (
        <div className="drop-text">
          <strong>Drag and drop your PDF here</strong>
          <span>or click to browse (PDF only, max 5 MB)</span>
        </div>
      )}
    </div>
  );
}