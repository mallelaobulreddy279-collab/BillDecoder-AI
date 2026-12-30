import io, json, sys, time, secrets, sqlite3
from decimal import DecimalException
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))

from fastapi import FastAPI, UploadFile, HTTPException, Depends, Header
from fastapi.responses import Response, FileResponse
from pydantic import BaseModel, Field
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape
from ai_engine.pipeline import run
from ai_engine.verification.total_verifier import verify
from .db import q, hash_pw, digest, new_session

app = FastAPI(title="BillDecoder AI")
MAGIC = (b"%PDF", b"\x89PNG", b"\xff\xd8\xff")
tries = {}

class Creds(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200)
    password: str = Field(min_length=8, max_length=100)

def user(authorization: str = Header("")):
    rows = q("SELECT user_id FROM sessions WHERE token=? AND expires>?", (digest(authorization.removeprefix("Bearer ")), time.time()))
    if not rows:
        raise HTTPException(401, "Please log in.")
    return rows[0]["user_id"]

@app.get("/api/health")
def health():
    return {"ok": True}

@app.post("/api/register")
def register(c: Creds):
    salt = secrets.token_bytes(16)
    try:
        uid = q("INSERT INTO users(email,salt,pw) VALUES(?,?,?)", (c.email.lower(), salt, hash_pw(c.password, salt)))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "That email is already registered.")
    return {"token": new_session(uid)}

@app.post("/api/login")
def login(c: Creds):
    email = c.email.lower()
    recent = [t for t in tries.get(email, []) if t > time.time() - 300]
    if len(recent) >= 5:
        raise HTTPException(429, "Too many attempts. Wait 5 minutes.")
    r = q("SELECT * FROM users WHERE email=?", (email,))
    if not r or not secrets.compare_digest(r[0]["pw"], hash_pw(c.password, r[0]["salt"])):
        tries[email] = recent + [time.time()]
        raise HTTPException(401, "Wrong email or password.")
    return {"token": new_session(r[0]["id"])}

@app.post("/api/logout")
def logout(authorization: str = Header("")):
    q("DELETE FROM sessions WHERE token=?", (digest(authorization.removeprefix("Bearer ")),))
    return {"ok": True}

def check(uid, bill, skip=0):
    try:
        result = verify(bill)
    except (DecimalException, TypeError, AttributeError):
        raise HTTPException(422, "Use numbers only in quantity, price and total fields.")
    inv = bill.get("invoice_number")
    if inv and any(b["id"] != skip and b["bill"].get("invoice_number") == inv for b in bills(uid)):
        result["findings"].append({"level": "yellow", "message": f"Invoice {inv} is already in your history."})
        if result["status"] == "green":
            result["status"] = "yellow"
    return result

def bills(uid=Depends(user)):
    rows = q("SELECT * FROM bills WHERE user_id=? ORDER BY id DESC", (uid,))
    return [{"id": r["id"], "created": r["created"], **json.loads(r["data"])} for r in rows]

app.get("/api/bills")(bills)

def one(bid, uid):
    for b in bills(uid):
        if b["id"] == bid:
            return b
    raise HTTPException(404, "Bill not found.")

@app.get("/api/bills/{bid}")
def get_bill(bid: int, uid=Depends(user)):
    return one(bid, uid)

@app.post("/api/upload")
def upload(file: UploadFile, uid=Depends(user)):
    data = file.file.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(413, "File is larger than 5 MB.")
    if not data.startswith(MAGIC):
        raise HTTPException(415, "Upload a PDF, PNG or JPG file.")
    try:
        bill = run(data)["bill"]
    except Exception:
        raise HTTPException(422, "Could not read this file. Check that Tesseract is installed, or try a clearer scan.")
    saved = json.dumps({"bill": bill, "result": check(uid, bill)})
    return {"id": q("INSERT INTO bills(user_id,data) VALUES(?,?)", (uid, saved))}

@app.put("/api/bills/{bid}")
def update(bid: int, bill: dict, uid=Depends(user)):
    one(bid, uid)
    q("UPDATE bills SET data=? WHERE id=?", (json.dumps({"bill": bill, "result": check(uid, bill, bid)}), bid))
    return one(bid, uid)

@app.delete("/api/bills/{bid}")
def delete(bid: int, uid=Depends(user)):
    one(bid, uid)
    q("DELETE FROM bills WHERE id=?", (bid,))
    return {"ok": True}

@app.get("/api/bills/{bid}/report")
def report(bid: int, uid=Depends(user)):
    b = one(bid, uid)
    s, buf = getSampleStyleSheet(), io.BytesIO()
    lines = [f"Merchant: {b['bill'].get('merchant_name') or 'not found'}", f"Status: {b['result']['status']}",
             f"Shown total: {b['result']['displayed_total']}", f"Calculated total: {b['result']['calculated_total']}"]
    lines += [f"{i.get('description')}: {i.get('quantity')} x {i.get('unit_price')} = {i.get('line_total')}" for i in b["bill"].get("items", [])]
    lines += [f["message"] for f in b["result"]["findings"]]
    lines += ["Automated arithmetic check only. It does not establish fraud or legal liability."]
    SimpleDocTemplate(buf).build([Paragraph("BillDecoder AI report", s["Title"])] + [Paragraph(escape(x), s["Normal"]) for x in lines])
    return Response(buf.getvalue(), media_type="application/pdf")

DIST = ROOT / "frontend" / "dist"

@app.get("/{path:path}")
def site(path: str):
    f = (DIST / path).resolve()
    if path.startswith("api/"):
        raise HTTPException(404, "Not found.")
    return FileResponse(f if f.is_file() and f.is_relative_to(DIST) else DIST / "index.html")
