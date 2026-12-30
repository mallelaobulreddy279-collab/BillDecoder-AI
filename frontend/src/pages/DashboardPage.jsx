import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api";

export default function DashboardPage() {
  const [bills, setBills] = useState();
  const [error, setError] = useState("");
  useEffect(() => { api("/bills").then(setBills).catch((e) => setError(e.message)); }, []);
  if (!bills) return <p className="py-10">{error || "Loading…"}</p>;
  const count = (s) => bills.filter((b) => b.result.status === s).length;
  const stats = [["Total bills", bills.length], ["Verified", count("green")], ["Needs review", count("yellow")], ["Calculation mismatch", count("red")]];
  const months = {};
  bills.forEach((b) => { const m = b.created.slice(0, 7); months[m] = (months[m] || 0) + (Number(b.result.displayed_total) || 0); });
  const max = Math.max(1, ...Object.values(months));
  return (
    <main className="py-6">
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        {stats.map(([label, n]) => <div key={label} className="card"><p className="muted">{label}</p><p className="text-3xl font-bold">{n}</p></div>)}
      </div>
      <section className="card mt-4">
        <h2 className="mb-3 font-bold">Bill totals by upload month</h2>
        {bills.length === 0 && <p className="muted">No bills yet. <Link to="/upload" className="underline">Upload your first one.</Link></p>}
        {Object.entries(months).map(([m, v]) => (
          <div key={m} className="my-2"><p>{m}: ₹{v.toFixed(2)}</p><div className="h-3 rounded bg-gradient-to-r from-blue-600 to-violet-600" style={{ width: `${(v / max) * 100}%` }} /></div>
        ))}
      </section>
      <Link to="/upload" className="btn mt-4">Upload a bill</Link>
    </main>
  );
}
