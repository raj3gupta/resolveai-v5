"""Search a curated export of independently resolved operational incidents."""

import math
import json
import os
from pathlib import Path

import httpx


def retrieve(logs):
    path = Path(os.environ["RESOLVEAI_HISTORY"])
    records = [
        json.loads(line) for line in path.read_text().splitlines() if line.strip()
    ]
    eligible = [
        r
        for r in records
        if r.get("split") == "production"
        and r.get("resolved") is True
        and all(
            r.get(k) for k in ("incident_id", "symptoms", "evidence", "cause", "fix")
        )
    ]
    if not eligible:
        return []
    texts = [json.dumps(logs)] + [
        json.dumps([r["symptoms"], r["evidence"]]) for r in eligible
    ]
    response = httpx.post(
        "http://127.0.0.1:11434/api/embed",
        json={
            "model": os.getenv("RESOLVEAI_EMBED_MODEL", "nomic-embed-text"),
            "input": texts,
        },
        timeout=60,
        trust_env=False,
    )
    response.raise_for_status()
    q, *vectors = response.json()["embeddings"]

    def cosine(v):
        denom = math.sqrt(sum(x * x for x in q) * sum(x * x for x in v))
        return sum(a * b for a, b in zip(q, v, strict=True)) / denom if denom else 0

    ranked = sorted(
        zip(vectors, eligible, strict=True),
        key=lambda pair: cosine(pair[0]),
        reverse=True,
    )
    return [
        {k: r[k] for k in ("incident_id", "symptoms", "evidence", "cause", "fix")}
        for v, r in ranked[:2]
        if cosine(v) > 0
    ]
