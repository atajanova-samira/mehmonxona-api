"""Mehmonxona API (FastAPI + PostgreSQL). Atajanova Samira, 8-mustaqil ish."""

import os

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.narx import bron_kerakmi, sotuv_narxi

VERSIYA = os.getenv("VERSIYA", "dev")
DSN = os.getenv("DATABASE_URL", "postgresql://mehmonxona:mehmonxona@localhost:5432/mehmonxona")

app = FastAPI(title="Mehmonxona API", version=VERSIYA)


def ulanish():
    return psycopg.connect(DSN, autocommit=True)


class Sotuv(BaseModel):
    xona_id: int
    soni: int = Field(gt=0, le=100)
    bron_raqami: str | None = None


@app.get("/health")
def health():
    with ulanish() as c:
        c.execute("SELECT 1")
    return {"holat": "ok", "versiya": VERSIYA}


@app.get("/api/xonalar")
def xonalar():
    with ulanish() as c:
        rows = c.execute("SELECT id, nomi, guruh, tannarx, qoldiq FROM xonalar ORDER BY id").fetchall()
    return [
        {
            "id": r[0],
            "nomi": r[1],
            "guruh": r[2],
            "narx": sotuv_narxi(r[3]),
            "qoldiq": r[4],
            "bron": bron_kerakmi(r[2]),
        }
        for r in rows
    ]


@app.post("/api/sotuv", status_code=201)
def sotuv(s: Sotuv):
    with ulanish() as c:
        xona = c.execute("SELECT nomi, guruh, tannarx FROM xonalar WHERE id = %s", (s.xona_id,)).fetchone()
        if xona is None:
            raise HTTPException(404, "Xona topilmadi")
        if bron_kerakmi(xona[1]) and not s.bron_raqami:
            raise HTTPException(422, "Bu xona faqat bron bilan sotiladi")
        r = c.execute(
            "UPDATE xonalar SET qoldiq = qoldiq - %s WHERE id = %s AND qoldiq >= %s RETURNING qoldiq",
            (s.soni, s.xona_id, s.soni),
        ).fetchone()
        if r is None:
            raise HTTPException(409, "Omborda yetarli xona yo'q")
        summa = sotuv_narxi(xona[2]) * s.soni
        c.execute("INSERT INTO bandlovlar (xona_id, soni, summa) VALUES (%s, %s, %s)", (s.xona_id, s.soni, summa))
    return {"xona": xona[0], "soni": s.soni, "summa": summa, "qoldiq": r[0]}
