export async function api(path, { method = "GET", body, blob } = {}) {
  const headers = {};
  const token = sessionStorage.getItem("token");
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body && !(body instanceof FormData)) { headers["Content-Type"] = "application/json"; body = JSON.stringify(body); }
  const res = await fetch("/api" + path, { method, headers, body });
  if (res.ok) return blob ? res.blob() : res.json();
  if (res.status === 401 && token) { sessionStorage.removeItem("token"); location.href = "/login"; }
  const data = await res.json().catch(() => ({}));
  throw new Error(typeof data.detail === "string" ? data.detail : "Check your details. Passwords need 8 or more characters.");
}
