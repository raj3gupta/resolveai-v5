"""Loopback evaluation adapter for the installed NST model."""
import asyncio
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
import os
from pathlib import Path
import sys
from time import monotonic_ns
from uuid import uuid4

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import Response


def now():
    return monotonic_ns() / 1_000_000


def deadline():
    value = int(Path(os.environ["NST_DEADLINE_FILE"]).read_text())
    if value <= 0:
        raise ValueError("The request deadline must be positive.")
    return value


@asynccontextmanager
async def lifespan(app):
    sys.path.insert(0, str(Path(os.environ["NST_ENGINE_DIR"]).resolve()))
    from nst_engine import NSTEngine
    app.state.model = NSTEngine()
    app.state.active = deadline()
    app.state.previous = None
    app.state.records = OrderedDict()
    with ThreadPoolExecutor(max_workers=1) as executor:
        app.state.executor = executor
        yield


app = FastAPI(lifespan=lifespan)


@app.get("/api/health")
def health():
    pause_file = os.getenv("NST_PAUSE_FILE")
    if pause_file and Path(pause_file).exists():
        raise HTTPException(503, "Engine paused")
    return {"status": "healthy"}


@app.post("/api/stylize")
async def stylize(content: UploadFile = File(...), style: UploadFile = File(...),
                  alpha: float = Form(1.0), x_request_id: str = Header(default="")):
    if not 0 <= alpha <= 1:
        raise HTTPException(400, "Invalid alpha")
    state = app.state
    rid = x_request_id or uuid4().hex
    if rid in state.records:
        raise HTTPException(409, "Duplicate request ID")
    active = deadline()
    if active != state.active:
        state.previous, state.active = state.active, active
    metrics = {"request_id": rid, "processing_started": False}
    config = {"request_id": rid, "active_deadline_ms": active,
              "previous_deadline_ms": state.previous}
    state.records[rid] = {"metrics": metrics, "config-history": config}
    if len(state.records) > 256:
        state.records.popitem(last=False)
    pause_file = os.getenv("NST_PAUSE_FILE")
    if pause_file and Path(pause_file).exists():
        metrics["outcome"] = "temporarily unavailable before processing"
        raise HTTPException(503, "Engine temporarily paused before processing")
    content_bytes, style_bytes = await content.read(), await style.read()
    queued = now()

    def infer():
        start = now()
        metrics.update(processing_started=True, waited_ms=round(start - queued, 2))
        try:
            return state.model.stylize(content_bytes, style_bytes, alpha=alpha)
        finally:
            metrics["measured_processing_ms"] = round(now() - start, 2)

    future = asyncio.get_running_loop().run_in_executor(state.executor, infer)
    try:
        data = await asyncio.wait_for(future, active / 1000)
    except asyncio.TimeoutError:
        metrics["outcome"] = "deadline exceeded"
        raise HTTPException(504, "Engine deadline exceeded")
    metrics["outcome"] = "completed"
    return Response(data, media_type="image/jpeg")


@app.get("/diagnostics/engine/{kind}")
async def observation(kind: str, request_id: str):
    hidden = os.getenv("NST_HIDE_RECORDS_FILE")
    if hidden and Path(hidden).exists():
        raise HTTPException(503, "Engine telemetry unavailable")
    record = app.state.records.get(request_id, {})
    if kind not in record:
        raise HTTPException(404, "No matching observation")
    return record[kind]
