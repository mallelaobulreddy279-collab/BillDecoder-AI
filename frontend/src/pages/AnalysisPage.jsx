import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../services/api";

const label = { green: ["Verified", "text-green-400"], yellow: ["Needs review", "text-amber-400"], red: ["Calculation mismatch", "text-red-400"] };

export default function AnalysisPage() {
  const { id } = useParams();
  const [data, setData] = useState();
  const [bill, setBill] = useState();
  const [msg, setMsg] = useState("");
  const load = (d) => { setData(d); setBill(d.bill); };
  useEffect(() => { api(`/bills/${id}`).then(load).catch((e) => setMsg(e.message)); }, [id]);
  if (!data) return <p className="py-10">{msg || "Loading…"}</p>;
  const set = (k, v) => setBill({ ...bill, [k]: v });
  const setItem = (i, k, v) => set("items", bill.items.map((it, n) => (n === i ? { ...it, [k]: v } : it)));
  const [status, color] = label[data.result.status];
  async function save() {
    try { load(await api(`/bills/${id}`, { method: "PUT", body: bill })); setMsg("Saved and checked again."); }
    catch (e) { setMsg(e.message); }
  }
  async function download() {
    try {
      const url = URL.createObjectURL(await api(`/bills/${id}/report`, { blob: true }));
      Object.assign(document.createElement("a"), { href: url, download: `bill-${id}.pdf` }).click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (e) { setMsg(e.message); }
  }
  return (
    <main className="space-y-4 py-6">
      <section className="card">
        <h1 className={`text-2xl font-bold ${color}`}>{status}</h1>
        <p>Shown: ₹{data.result.displayed_total ?? "not found"} | Calculated: ₹{data.result.calculated_total ?? "unknown"}</p>
        <ul className="mt-2 list-disc pl-5">{data.result.findings.map((f, i) => <li key={i}>{f.message}</li>)}</ul>
        {data.result.status === "green" && <p className="muted">The amounts read from this bill add up.</p>}
      </section>
      <section className="card">
        <h2 className="font-bold">Correct anything that was misread</h2>
        <div className="my-3 grid gap-3 md:grid-cols-3">
          {["merchant_name", "invoice_number", "bill_date", "tax_total", "discount", "grand_total"].map((k) => (
            <label key={k} className="muted capitalize">{k.replace("_", " ")}<input className="field text-white" value={bill[k] ?? ""} onChange={(e) => set(k, e.target.value)} /></label>
          ))}
        </div>
        <div className="overflow-x-auto"><table className="w-full">
          <thead><tr className="muted text-left"><th>Item</th><th>Quantity</th><th>Price</th><th>Total</th><th /></tr></thead>
          <tbody>{bill.items.map((it, i) => (
            <tr key={i}>
              {["description", "quantity", "unit_price", "line_total"].map((k) => <td key={k}><input aria-label={k} className="field" value={it[k] ?? ""} onChange={(e) => setItem(i, k, e.target.value)} /></td>)}
              <td><button onClick={() => set("items", bill.items.filter((_, n) => n !== i))}>Remove</button></td>
            </tr>
          ))}</tbody>
        </table></div>
        <div className="mt-3 flex flex-wrap gap-3">
          <button className="btn" onClick={() => set("items", [...bill.items, { description: "", quantity: "", unit_price: "", line_total: "" }])}>Add item</button>
          <button className="btn" onClick={save}>Save and recheck</button>
          <button className="btn" onClick={download}>Download report</button>
        </div>
        {msg && <p role="status" className="mt-2">{msg}</p>}
      </section>
    </main>
  );
}
