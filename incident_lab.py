"""Loopback monitored workload. Fault selection belongs to the operator environment."""

from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager, closing
from datetime import datetime, timezone
import socket
import mmap
import json
from queue import Queue
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Thread, Event, Lock
from time import monotonic, time
from typing import Literal
from uuid import uuid4

import httpx
import psutil
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse


def now():
    return datetime.now(timezone.utc).isoformat()


def record_change(state, row):
    with state.change_log.open("a") as out:
        out.write(json.dumps(row) + "\n")


@asynccontextmanager
async def lifespan(app):
    fault = os.getenv("RESOLVEAI_FAULT", "healthy")
    stop = Event()
    slow = Event()
    if fault == "slow-upstream":
        slow.set()

    # Each probe uses its own local socket so a late reply cannot satisfy a later request.
    connections = Queue()

    def engine_loop():
        while True:
            channel = connections.get()
            if channel is None:
                return
            with channel:
                try:
                    if channel.recv(1) == b"?" and fault != "upstream-down":
                        stop.wait(
                            0.8
                            if slow.is_set()
                            else 0.2 if fault == "degraded-not-failing" else 0.015
                        )
                        channel.sendall(b"!")
                except OSError:
                    pass

    worker = Thread(target=engine_loop, daemon=True)
    if fault != "upstream-down":
        worker.start()

    def probe(timeout):
        local, remote = socket.socketpair()
        with local:
            if worker.is_alive():
                connections.put(remote)
            else:
                remote.close()
            local.settimeout(timeout)
            local.sendall(b"?")
            if local.recv(1) != b"!":
                raise ConnectionError("Engine closed the stream")

    with TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=1) as pool:
        s = app.state
        s.lock = Lock()
        s.redact = fault == "redacted-log"
        s.pool = pool
        s.queue_gate = Event()
        if fault not in ("queue-backlog", "compound-config-queue"):
            s.queue_gate.set()
        s.waiting = s.active = 0
        s.logs = deque(maxlen=1000)
        s.change_log = Path(tmp, "changes.jsonl")
        s.change_log.touch()
        s.config = {"deadline_ms": "500", "token_expiry": int(time()) + 3600}
        for key, value in {
            "bad-config": ("deadline_ms", "invalid"),
            "bad-deployment": ("deadline_ms", "1"),
            "compound-config-queue": ("deadline_ms", "1"),
            "expired-credentials": ("token_expiry", int(time()) - 1),
        }.items():
            if fault == key:
                field, new = value
                old = s.config[field]
                s.config[field] = new
                record_change(
                    s, dict(time=now(), field=field, previous=old, current=new)
                )
        s.database = Path(tmp, "items.db")
        with closing(sqlite3.connect(s.database)) as db:
            db.execute("CREATE TABLE items(id INTEGER PRIMARY KEY)")
        if fault in ("db-unreachable", "compound-db-cpu", "redacted-log", "noisy-logs"):
            s.database = Path(tmp, "offline.db")
        s.output = Path(tmp, "outputs.db")
        with closing(sqlite3.connect(s.output)) as db:
            db.execute("CREATE TABLE outputs(id TEXT)")
        s.mode = "ro" if fault == "readonly-output" else "rw"
        s.probe = probe
        s.baseline_rss = psutil.Process().memory_info().rss
        allocation = None
        if fault == "memory-pressure":
            allocation = mmap.mmap(-1, 48 * 1024**2)
            for offset in range(0, len(allocation), mmap.PAGESIZE):
                allocation[offset] = 1

        def burn():
            while not stop.is_set():
                sum(i * i for i in range(10000))

        if fault in ("high-cpu", "compound-db-cpu"):
            Thread(target=burn, daemon=True).start()
        try:
            if fault in ("queue-backlog", "compound-config-queue"):
                for _ in range(6):
                    submit(s, s.queue_gate.wait)
            if fault in ("noisy-logs", "stale-error"):
                for i in range(24 if fault == "noisy-logs" else 1):
                    component = "database" if i % 2 == 0 else "configuration"
                    try:
                        if component == "database":
                            query_db(Path(tmp, "previously-offline.db"))
                        else:
                            int("invalid deadline")
                    except (sqlite3.Error, ValueError) as error:
                        s.logs.append(
                            dict(
                                time=(
                                    now()
                                    if fault == "noisy-logs"
                                    else datetime.fromtimestamp(
                                        time() - 3600, timezone.utc
                                    ).isoformat()
                                ),
                                request_id=str(uuid4()),
                                level="ERROR",
                                component=component,
                                message=f"{type(error).__name__}: {error}",
                            )
                        )
            yield
        finally:
            stop.set()
            s.queue_gate.set()
            pool.shutdown(wait=True, cancel_futures=True)
            connections.put(None)
            if worker.is_alive():
                worker.join()
            if allocation is not None:
                allocation.close()


app = FastAPI(lifespan=lifespan)


def submit(s, fn):
    with s.lock:
        s.waiting += 1

    def work():
        with s.lock:
            s.waiting -= 1
            s.active += 1
        try:
            return fn()
        finally:
            with s.lock:
                s.active -= 1

    return s.pool.submit(work)


def query_db(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("SELECT count(*) FROM items").fetchone()


@app.get("/health")
def health():
    return {"status": "alive"}


@app.post("/work")
def workload():
    s = app.state
    rid = str(uuid4())
    phase = "database"
    start = monotonic()
    try:
        query_db(s.database)
        phase = "resources"
        proc = psutil.Process()
        rss = proc.memory_info().rss
        cpu = proc.cpu_percent(0.1)
        if rss - s.baseline_rss >= 40 * 1024**2:
            raise MemoryError(
                f"RSS {rss} exceeded startup budget {s.baseline_rss + 40 * 1024**2}"
            )
        if cpu >= 75:
            raise RuntimeError(f"CPU admission limit exceeded: {cpu}%")
        phase = "credentials"
        if time() >= s.config["token_expiry"]:
            raise PermissionError("credential expired")
        phase = "configuration"
        deadline = int(s.config["deadline_ms"]) / 1000
        phase = "queue"
        submit(s, lambda: None).result(timeout=0.3)
        phase = "engine"
        s.probe(deadline)
        phase = "storage"
        with closing(
            sqlite3.connect(s.output.as_uri() + "?mode=" + s.mode, uri=True)
        ) as db:
            db.execute("INSERT INTO outputs VALUES (?)", (rid,))
            db.commit()
        status, message = 200, "output persisted"
    except (
        MemoryError,
        RuntimeError,
        ValueError,
        OSError,
        TimeoutError,
        sqlite3.Error,
        httpx.HTTPError,
    ) as exc:
        status, message = 503, f"{type(exc).__name__}: {exc}"
    row = dict(
        time=now(),
        request_id=rid,
        level="INFO" if status == 200 else "ERROR",
        component="application" if s.redact else phase,
        message="request failed" if s.redact and status != 200 else message,
        elapsed_ms=round((monotonic() - start) * 1000, 2),
    )
    with s.lock:
        s.logs.append(row)
    return JSONResponse({"request_id": rid, "status": status}, status_code=status)


@app.get("/diagnostics/logs")
def logs(
    level: Literal["INFO", "ERROR"] | None = None,
    request_id: str | None = None,
    since_minutes: int = Query(30, ge=1, le=1440),
    keyword: str = "",
    limit: int = Query(40, ge=1, le=100),
):
    with app.state.lock:
        rows = list(app.state.logs)
    return {
        "entries": [
            r
            for r in rows
            if (not level or r["level"] == level)
            and (not request_id or r["request_id"] == request_id)
            and keyword.lower() in r["message"].lower()
            and datetime.fromisoformat(r["time"]).timestamp()
            >= time() - 60 * since_minutes
        ][-limit:]
    }


@app.get("/diagnostics/metrics")
def metrics(metric: Literal["cpu", "memory", "disk"]):
    p = psutil.Process()
    if metric == "cpu":
        return {"process_percent": p.cpu_percent(0.15)}
    if metric == "memory":
        return {
            "rss_bytes": p.memory_info().rss,
            "startup_bytes": app.state.baseline_rss,
        }
    return {"free_bytes": psutil.disk_usage(app.state.output.parent).free}


@app.get("/diagnostics/changes")
def changes():
    with app.state.lock:
        return {
            "changes": [
                json.loads(line)
                for line in app.state.change_log.read_text().splitlines()
            ],
            "config": dict(app.state.config),
            "unix_time": time(),
        }


@app.get("/diagnostics/dependency")
def dependency(name: Literal["database", "engine", "storage"]):
    s = app.state
    try:
        if name == "database":
            query_db(s.database)
        elif name == "engine":
            start = monotonic()
            s.probe(2)
            return {"reachable": True, "ms": round(1000 * (monotonic() - start), 2)}
        else:
            return {"exists": s.output.is_file(), "sqlite_open_mode": s.mode}
        return {"reachable": True}
    except (sqlite3.Error, OSError, httpx.HTTPError) as exc:
        return {"reachable": False, "error": type(exc).__name__}


@app.get("/diagnostics/queue")
def queue():
    with app.state.lock:
        return {"depth": app.state.waiting, "busy": app.state.active, "workers": 1}
