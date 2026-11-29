"""Run the read-only incident investigation from an alert file."""

import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
import httpx

from incident_memory import retrieve
from investigation import investigate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("alert", type=Path)
    parser.add_argument("--version", choices=("incident",), default="incident")
    parser.add_argument("--budget", type=int, choices=range(3, 13), default=8)
    parser.add_argument("--rag", action="store_true")
    parser.add_argument("--no-context", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    load_dotenv()
    alert = json.loads(args.alert.read_text())
    with httpx.Client(
        base_url=os.getenv("RESOLVEAI_BASE_URL", "http://127.0.0.1:8000"),
        trust_env=False,
        timeout=5,
    ) as http:
        report = investigate(
            http,
            Groq(timeout=30, max_retries=0),
            os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            alert["request_id"],
            budget=args.budget,
            context=not args.no_context,
            memory=retrieve if args.rag else None,
        )
    result = json.dumps(report, indent=2)
    if args.output:
        args.output.write_text(result + "\n")
    print(result)


if __name__ == "__main__":
    main()
