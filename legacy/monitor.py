"""Probe the demo endpoint and print an alert payload to stdout."""

import json
import os

import sys
from pathlib import Path as ProjectPath
sys.path.insert(0, str(ProjectPath(__file__).resolve().parents[1]))

from legacy.diagnostics import read_endpoint


def build_alert(probe):
    status = probe.get("http_status")
    return {
        "service": os.getenv("RESOLVEAI_SERVICE", "items-api"),
        "endpoint": "GET " + os.getenv("RESOLVEAI_PROBE_PATH", "/items"),
        "http_status": status,
        "observation": probe,
        "message": "Probe succeeded" if status == 200 and probe.get("body", {}).get("reachable", True) else "Probe failed",
    }


if __name__ == "__main__":
    print(json.dumps(build_alert(read_endpoint(os.getenv("RESOLVEAI_PROBE_PATH", "/items"))), indent=2))
