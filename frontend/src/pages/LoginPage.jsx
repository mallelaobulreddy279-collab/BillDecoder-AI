import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../services/api";

export default function LoginPage({ mode = "login" }) {
  const [error, setError] = useState("");
  const go = useNavigate();
  const title = mode === "login" ? "Log in" : "Create account";
  async function submit(e) {
    e.preventDefault();
    try {
      const { token } = await api("/" + mode, { method: "POST", body: Object.fromEntries(new FormData(e.target)) });
      sessionStorage.setItem("token", token);
      go("/dashboard");
    } catch (err) { setError(err.message); }
  }
  return (
    <form onSubmit={submit} className="card mx-auto mt-10 max-w-sm space-y-3">
      <h1 className="text-2xl font-bold">{title}</h1>
      <input className="field" name="email" type="email" placeholder="Email" aria-label="Email" required />
      <input className="field" name="password" type="password" placeholder="Password (8+ characters)" aria-label="Password" minLength={8} required />
      {error && <p role="alert" className="text-red-400">{error}</p>}
      <button className="btn w-full">{title}</button>
    </form>
  );
}
