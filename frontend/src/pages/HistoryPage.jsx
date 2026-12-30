import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api";

export default function HistoryPage() {
  const [bills, setBills] = useState([]);
  const [search, setSearch] = useState("");
  const [msg, setMsg] = useState("");
  const load = () => api("/bills").then(setBills).catch((e) => setMsg(e.message));
  useEffect(() => { load(); }, []);
  const [asking, setAsking] = useState();
  async function remove(id) {
    try { await api(`/bills/${id}`, { method: "DELETE" }); load(); } catch (e) { setMsg(e.message); }
  }
  const shown = bills.filter((b) => (b.bill.merchant_name || "").toLowerCase().includes(search.toLowerCase()));
  return (
    <main className="space-y-3 py-6">
      <input className="field" placeholder="Search by merchant" aria-label="Search by merchant" value={search} onChange={(e) => setSearch(e.target.value)} />
      {msg && <p role="alert">{msg}</p>}
      {shown.length === 0 && <p className="muted">No bills found.</p>}
      {shown.map((b) => (
        <div key={b.id} className="card flex flex-wrap gap-4">
          <Link to={`/bills/${b.id}`} className="mr-auto underline">{b.bill.merchant_name || "Unnamed bill"}</Link>
          <span>₹{b.result.displayed_total ?? "?"}</span><span className="muted">{b.created.slice(0, 10)}</span>
          <button className="text-red-400" onClick={() => (asking === b.id ? remove(b.id) : setAsking(b.id))}>{asking === b.id ? "Confirm delete" : "Delete"}</button>
        </div>
      ))}
    </main>
  );
}
