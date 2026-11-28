"""Read-only HTTP checks against the fixed local demo address."""

import os

import httpx
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("RESOLVEAI_BASE_URL", "http://127.0.0.1:8000")
CHECKS = {
    "check_app_health": ("/health", "Check whether the API process responds to its liveness endpoint."),
    "get_recent_logs": ("/diagnostics/logs", "Read up to 20 recent application log records, oldest first."),
    "check_database": ("/diagnostics/database", "Check application database connectivity using the configured service diagnostic."),
}


def read_endpoint(path):
    try:
        response = httpx.get(BASE_URL + path, timeout=3, trust_env=False)
    except httpx.RequestError as error:
        return {"error": f"{type(error).__name__}: {error}"}

    try:
        body = response.json()
    except ValueError:
        body = {"error": "Endpoint did not return JSON"}

    return {"http_status": response.status_code, "body": body}


def request_reader(request_id, engine_url):
    """Read engine records for this alert and filter application logs to this request."""
    def read(path):
        if path.startswith("/diagnostics/engine/"):
            try:
                response = httpx.get(engine_url.rstrip("/") + path, params={"request_id": request_id},
                                     timeout=3, trust_env=False)
                return {"http_status": response.status_code, "body": response.json()}
            except (httpx.RequestError, ValueError) as error:
                return {"error": type(error).__name__}
        result = read_endpoint(path)
        if path == "/diagnostics/logs" and result.get("http_status") == 200:
            entries = result["body"].get("entries", [])
            result["body"] = {"entries": [entry for entry in entries
                                          if request_id in entry.get("message", "")]}
        return result
    return read
