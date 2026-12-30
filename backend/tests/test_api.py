import io, os, tempfile
os.environ["DB_PATH"] = tempfile.mktemp()
from PIL import Image, ImageDraw, ImageFont
from fastapi.testclient import TestClient
from backend.app.main import app

def test_flow():
    c = TestClient(app)
    cred = {"email": "a@b.com", "password": "password1"}
    h = {"Authorization": "Bearer " + c.post("/api/register", json=cred).json()["token"]}
    assert c.get("/api/bills").status_code == 401
    assert c.post("/api/login", json={**cred, "password": "wrongpass"}).status_code == 401
    assert c.post("/api/upload", headers=h, files={"file": ("x.png", b"bad")}).status_code == 415
    img, buf = Image.new("RGB", (900, 300), "white"), io.BytesIO()
    ImageDraw.Draw(img).multiline_text((30, 30), "Ravi Stores\nRice 2 60.00 120.00\nTotal 150.00", fill="black", font=ImageFont.load_default(size=36), spacing=20)
    img.save(buf, "PNG")
    bid = c.post("/api/upload", headers=h, files={"file": ("a.png", buf.getvalue())}).json()["id"]
    b = c.get(f"/api/bills/{bid}", headers=h).json()
    assert b["result"]["status"] == "red"
    b["bill"]["grand_total"] = "120.00"
    assert c.put(f"/api/bills/{bid}", headers=h, json=b["bill"]).json()["result"]["status"] == "green"
    assert c.get(f"/api/bills/{bid}/report", headers=h).content.startswith(b"%PDF")
    other = c.post("/api/register", json={**cred, "email": "c@d.com"}).json()["token"]
    assert c.get(f"/api/bills/{bid}", headers={"Authorization": "Bearer " + other}).status_code == 404
