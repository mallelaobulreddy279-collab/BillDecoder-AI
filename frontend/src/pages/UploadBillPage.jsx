import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../services/api";

export default function UploadBillPage() {
  const [file, setFile] = useState();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const go = useNavigate();
  function choose(f) {
    setError("");
    if (f && f.size > 5 * 1024 * 1024) return setError("File is larger than 5 MB.");
    setFile(f);
  }
  async function send() {
    setBusy(true);
    const body = new FormData();
    body.append("file", file);
    try { const { id } = await api("/upload", { method: "POST", body }); go(`/bills/${id}`); }
    catch (e) { setError(e.message); setBusy(false); }
  }
  return (
    <main className="py-8">
      <label className="card block border-dashed py-14 text-center" onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); choose(e.dataTransfer.files[0]); }}>
        <p className="mb-3">Drop a bill here, or choose a PDF, PNG or JPG (up to 5 MB)</p>
        <input type="file" accept=".pdf,.png,.jpg,.jpeg" onChange={(e) => choose(e.target.files[0])} />
      </label>
      {file && <p className="mt-3">{file.name} <button className="ml-3 underline" onClick={() => setFile()}>Remove</button></p>}
      {error && <p role="alert" className="mt-3 text-red-400">{error}</p>}
      <button className="btn mt-4 disabled:opacity-40" disabled={!file || busy} onClick={send}>{busy ? "Reading your bill…" : "Analyze bill"}</button>
    </main>
  );
}
