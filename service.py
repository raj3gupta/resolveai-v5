"""Local FastAPI demo. Restart the process to switch scenarios."""

import argparse
from collections import deque
from contextlib import asynccontextmanager, closing
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from fastapi import FastAPI, HTTPException

SCENARIOS = ("healthy", "db-down", "api-error")


def create_app(scenario):
    logs = deque(maxlen=20)

    def log(level, operation, message):
        logs.append({
            "time": datetime.now(timezone.utc).isoformat(),
            "level": level,
            "operation": operation,
            "message": message,
        })

    @asynccontextmanager
    async def lifespan(app):
        with TemporaryDirectory(prefix="resolveai-") as directory:
            db = Path(directory) / "items.sqlite"
            with closing(sqlite3.connect(db)) as connection:
                connection.execute("CREATE TABLE items (name TEXT)")
                connection.execute("INSERT INTO items VALUES ('demo item')")
                connection.commit()
            if scenario == "db-down":
                db = db.with_name("missing.sqlite")
            # Read-only mode makes opening a missing file fail instead of creating it.
            app.state.db_uri = db.as_uri() + "?mode=ro"
            log("INFO", "startup", "Items API started")
            yield

    app = FastAPI(lifespan=lifespan)

    def query(sql):
        with closing(sqlite3.connect(app.state.db_uri, uri=True, timeout=1)) as connection:
            return connection.execute(sql).fetchall()

    @app.get("/items")
    def items():
        try:
            names = [row[0] for row in query("SELECT name FROM items")]
            if scenario == "api-error":
                # Missing response field triggers a real exception inside the handler.
                names = [{"name": name}["display_name"] for name in names]
        except sqlite3.Error as error:
            log("ERROR", "GET /items", f"{type(error).__name__}: {error}")
            raise HTTPException(503, "Dependency unavailable") from error
        except KeyError as error:
            log("ERROR", "GET /items", f"Response formatting failed: {type(error).__name__}: {error}")
            raise HTTPException(500, "Internal server error") from error
        log("INFO", "GET /items", "Request succeeded")
        return {"items": names}

    @app.get("/health")
    def health():
        return {"status": "alive"}

    @app.get("/diagnostics/logs")
    def recent_logs():
        return {"entries": list(logs)}

    @app.get("/diagnostics/database")
    def database():
        try:
            query("SELECT 1")
        except sqlite3.Error as error:
            return {"reachable": False, "error": f"{type(error).__name__}: {error}"}
        return {"reachable": True, "check": "SELECT 1 succeeded"}

    return app


if __name__ == "__main__":
    import uvicorn

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=SCENARIOS, default="healthy")
    args = parser.parse_args()
    uvicorn.run(create_app(args.scenario), host="127.0.0.1", port=8000)
