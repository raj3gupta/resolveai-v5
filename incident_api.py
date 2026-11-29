"""Persistent investigation API. Start with uvicorn incident_api:app on loopback."""

from contextlib import closing
import json
import os
import sqlite3
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, HTTPException
from groq import Groq
import httpx
from pydantic import BaseModel, Field

from investigation import investigate
from incident_memory import retrieve

load_dotenv()
app = FastAPI()


class Alert(BaseModel):
    request_id: str = Field(min_length=1, max_length=100)
    budget: int = Field(8, ge=3, le=12)
    context: bool = True
    memory: bool = False


def db():
    conn = sqlite3.connect(
        os.getenv("RESOLVEAI_REPORT_DB", "incidents.sqlite"), timeout=10
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS incidents(id TEXT PRIMARY KEY, report TEXT NOT NULL)"
    )
    return conn


def save(i, status, **fields):
    data = dict(incident_id=i, status=status, **fields)
    with closing(db()) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO incidents VALUES (?,?)", (i, json.dumps(data))
        )
        conn.commit()


def run(i, alert):
    try:
        with httpx.Client(
            base_url=os.getenv("RESOLVEAI_BASE_URL", "http://127.0.0.1:8000"),
            trust_env=False,
            timeout=5,
        ) as http:
            result = investigate(
                http,
                Groq(timeout=30, max_retries=0),
                os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
                alert.request_id,
                budget=alert.budget,
                context=alert.context,
                memory=retrieve if alert.memory else None,
            )
        save(i, "completed", **result)
    except Exception as error:
        save(i, "failed", error=type(error).__name__)


@app.post("/alerts", status_code=202)
def alert(body: Alert, tasks: BackgroundTasks):
    i = str(uuid4())
    save(i, "queued")
    tasks.add_task(run, i, body)
    return {"incident_id": i}


@app.get("/incidents/{i}")
def report(i: str):
    with closing(db()) as conn:
        row = conn.execute("SELECT report FROM incidents WHERE id=?", (i,)).fetchone()
    if not row:
        raise HTTPException(404)
    return json.loads(row[0])
