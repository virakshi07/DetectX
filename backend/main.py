from fastapi import FastAPI
from backend.ai_client import analyze_image
from backend.routing import route_department
from backend.priority import compute_priority
from sqlalchemy import create_engine, text
import uuid
import os
from pydantic import BaseModel, HttpUrl, Field
from fastapi.middleware.cors import CORSMiddleware


class ComplaintIn(BaseModel):
    image_url: str = Field(..., min_length=3)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)

# =========================
# DB CONNECTION
# =========================
DATABASE_URL = "postgresql://postgres:virakshi@localhost/road_ai"
engine = create_engine(DATABASE_URL)

# =========================
# FASTAPI APP
# =========================
app = FastAPI(title="Road Damage AI Backend")

# =========================
# REQUEST MODEL
# =========================
class ComplaintIn(BaseModel):
    image_url: str
    latitude: float
    longitude: float


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# POST /complaints
# =========================
@app.post("/complaints")
def create_complaint(data: ComplaintIn):
    cid = str(uuid.uuid4())

    # Call AI
    ai = analyze_image(data.image_url)

    severity = ai["severity"] if ai else None
    confidence = ai["confidence"] if ai else None

# Workflow logic
    priority = compute_priority(severity, confidence)
    department = route_department(severity)

    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO complaints (
                id,
                image_url,
                latitude,
                longitude,
                location,
                severity,
                confidence,
                department,
                status
            )
            VALUES (
                :id,
                :image_url,
                :lat,
                :lon,
                ST_SetSRID(ST_MakePoint(:lon,:lat),4326),
                :severity,
                :confidence,
                :department,
                'reported'
            )
        """), {
            "id": cid,
            "image_url": data.image_url,
            "lat": data.latitude,
            "lon": data.longitude,
            "severity": severity,
            "confidence": confidence,
            "department": department
        })

    return {
        "id": cid,
        "status": "reported",
        "severity": severity,
        "confidence": confidence,
        "priority": priority,
        "department": department
}

# =========================
# GET /complaints
# =========================
@app.get("/complaints")
def list_complaints():
    with engine.connect() as conn:
        rows = conn.execute(text("""
            SELECT
                id,
                image_url,
                latitude,
                longitude,
                status,
                severity,
                confidence,
                department,
                created_at
            FROM complaints
            ORDER BY created_at DESC
        """))

        complaints = [dict(r._mapping) for r in rows]

    return {"complaints": complaints}