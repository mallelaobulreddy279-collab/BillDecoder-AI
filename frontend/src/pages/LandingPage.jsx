import { Link } from "react-router-dom";
const features = [["Read the bill", "Text is pulled from PDF, PNG or JPG files."], ["Check the maths", "Line totals, tax, discount and final amount."], ["Spot repeats", "Repeated items and invoice numbers are flagged."]];
export default function LandingPage() {
  return (
    <main>
      <section className="py-16">
        <h1 className="text-4xl font-bold leading-tight md:text-6xl">Understand every charge.<br />Verify every bill.</h1>
        <p className="muted my-5 max-w-xl">Upload a bill, correct anything that was misread and get a clear explanation of what does not add up.</p>
        <Link to="/register" className="btn">Analyze your first bill</Link>
      </section>
      <section className="grid gap-4 md:grid-cols-3">
        {features.map(([t, d]) => <div key={t} className="card"><h2 className="font-bold">{t}</h2><p className="muted">{d}</p></div>)}
      </section>
      <section className="card mt-4"><h2 className="font-bold">Your privacy</h2><p className="muted">Uploaded files are read and then not kept. The extracted details are saved to your account and you can delete them.</p></section>
    </main>
  );
}
