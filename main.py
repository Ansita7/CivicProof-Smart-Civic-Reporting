from pathlib import Path
from datetime import datetime
import json, re, sqlite3, uuid
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

BASE = Path(__file__).parent
DB = BASE / "civicproof.db"
UPLOADS = BASE / "uploads"
UPLOADS.mkdir(exist_ok=True)

app = FastAPI(title="CivicProof API", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOADS), name="uploads")

CATEGORIES = {
    "pothole": ["pothole", "road", "hole", "ଗାତ", "ରାସ୍ତା"],
    "streetlight": ["streetlight", "street light", "light", "lamp", "ବତୀ", "ଲାଇଟ୍"],
    "garbage": ["garbage", "trash", "waste", "rubbish", "କଚରା", "ଆବର୍ଜନା"],
    "water_leakage": ["water leak", "leakage", "pipe", "ପାଣି", "ଲିକ୍"],
    "other": []
}

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY, description TEXT NOT NULL, category TEXT NOT NULL,
            language TEXT, location TEXT, latitude REAL, longitude REAL,
            image_path TEXT, status TEXT NOT NULL DEFAULT 'Submitted',
            created_at TEXT NOT NULL, duplicate_of TEXT
        )""")
init_db()

def classify(text):
    value = text.lower()
    for category, words in CATEGORIES.items():
        if category != "other" and any(word in value for word in words):
            return category
    return "other"

def find_duplicate(description, category, lat, lon):
    # Lightweight demo duplicate detection: same category and nearby coordinates.
    if lat is None or lon is None:
        return None
    with connect() as con:
        rows = con.execute(
            "SELECT id, latitude, longitude FROM reports WHERE category=? AND duplicate_of IS NULL",
            (category,)
        ).fetchall()
    for row in rows:
        if row["latitude"] is not None and row["longitude"] is not None:
            # Approx. 150 m radius. Replace with PostGIS in a production deployment.
            if abs(row["latitude"] - lat) < 0.0015 and abs(row["longitude"] - lon) < 0.0015:
                return row["id"]
    return None

@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/health")
def health():
    return {"status": "ok", "project": "CivicProof"}

@app.post("/api/reports")
async def create_report(
    description: str = Form(...),
    language: str = Form("en"),
    location: str = Form(""),
    latitude: str = Form(""),
    longitude: str = Form(""),
    image: UploadFile | None = File(None)
):
    description = description.strip()
    if len(description) < 5:
        raise HTTPException(400, "Please provide a little more detail.")
    lat = float(latitude) if latitude.strip() else None
    lon = float(longitude) if longitude.strip() else None
    category = classify(description)
    report_id = "CP-" + uuid.uuid4().hex[:8].upper()
    image_path = None

    if image and image.filename:
        suffix = Path(image.filename).suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
            raise HTTPException(400, "Upload a JPG, PNG or WEBP image.")
        safe_name = report_id + suffix
        target = UPLOADS / safe_name
        target.write_bytes(await image.read())
        image_path = f"/uploads/{safe_name}"

    duplicate_of = find_duplicate(description, category, lat, lon)
    with connect() as con:
        con.execute("""
        INSERT INTO reports
        (id, description, category, language, location, latitude, longitude,
         image_path, status, created_at, duplicate_of)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Submitted', ?, ?)
        """, (report_id, description, category, language, location, lat, lon,
              image_path, datetime.utcnow().isoformat(timespec="seconds"), duplicate_of))

    return {
        "id": report_id, "category": category, "status": "Submitted",
        "duplicate_of": duplicate_of, "image_path": image_path
    }

@app.get("/api/reports")
def list_reports():
    with connect() as con:
        rows = con.execute("SELECT * FROM reports ORDER BY created_at DESC").fetchall()
    return [dict(row) for row in rows]

@app.get("/api/reports/{report_id}")
def get_report(report_id: str):
    with connect() as con:
        row = con.execute("SELECT * FROM reports WHERE id=?", (report_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Report not found")
    return dict(row)

@app.patch("/api/reports/{report_id}/status")
def update_status(report_id: str, status: str = Form(...)):
    allowed = {"Submitted", "Assigned", "In Progress", "Resolved"}
    if status not in allowed:
        raise HTTPException(400, "Invalid status")
    with connect() as con:
        cur = con.execute("UPDATE reports SET status=? WHERE id=?", (status, report_id))
        if cur.rowcount == 0:
            raise HTTPException(404, "Report not found")
    return {"id": report_id, "status": status}
