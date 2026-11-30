"""Replay identical captured observations across context/memory ablations."""

import argparse
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

from dotenv import load_dotenv
from fastapi.testclient import TestClient
from groq import APIStatusError, Groq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from incident_lab import app
from investigation import investigate, observe, TOOLS
from incident_memory import retrieve
from model_client import invalid_generated_json, unexpected_generated_tool_call

CASES = dict(
    zip(
        (
            "healthy",
            "db-unreachable",
            "slow-upstream",
            "upstream-down",
            "bad-config",
            "readonly-output",
            "high-cpu",
            "memory-pressure",
            "bad-deployment",
            "queue-backlog",
            "expired-credentials",
        ),
        (
            "healthy",
            "database_unreachable",
            "engine_slow",
            "engine_down",
            "bad_config",
            "output_readonly",
            "cpu_pressure",
            "memory_pressure",
            "deadline_regression",
            "queue_backlog",
            "credential_expired",
        ),
        strict=True,
    )
)


HARD_CASES = {
    "compound-db-cpu": "database_unreachable",
    "compound-config-queue": "queue_backlog",
    "noisy-logs": "database_unreachable",
    "redacted-log": "database_unreachable",
    "degraded-not-failing": "healthy",
    "stale-error": "healthy",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--with-memory", action="store_true")
    parser.add_argument(
        "--resume-from",
        type=Path,
        help="Reuse fully scored cases from a previous run with the same model and profiles",
    )
    parser.add_argument("--suite", choices=("base", "hard", "all"), default="base")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--gate", choices=("on", "off"), default="on")
    parser.add_argument(
        "--compare-diagnostic-first",
        action="store_true",
        help="Run paired all-tools compact-context profiles on the same snapshots",
    )
    args = parser.parse_args()
    if args.compare_diagnostic_first and args.with_memory:
        parser.error(
            "--compare-diagnostic-first and --with-memory use different profiles"
        )
    if args.trials < 1:
        parser.error("--trials must be positive")
    suites = {"base": CASES, "hard": HARD_CASES}
    cases = [
        (suite, fault, truth)
        for suite, entries in suites.items()
        if args.suite in (suite, "all")
        for fault, truth in entries.items()
    ]
    load_dotenv()
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    client = Groq(timeout=30, max_retries=0)
    scores = {}
    saved = {}
    if args.resume_from:
        for line in args.resume_from.read_text().splitlines():
            row = json.loads(line)
            if (
                row.get("model") == model
                and isinstance(row.get("correct"), bool)
                and row.get("expected")
                == suites.get(row.get("suite"), {}).get(row["case"])
                and row.get("gate") == args.gate
            ):
                saved.setdefault(row["case"], {})[row["profile"], row["trial"]] = row
    profiles = [
        ("limited-tools", False, False),
        ("all-tools", False, False),
        ("context", True, False),
    ]
    if args.compare_diagnostic_first:
        profiles = [("context", True, False), ("context-diagnostic-first", True, False)]
    if args.with_memory:
        profiles.append(("memory", True, True))
    required = {
        (profile, trial)
        for profile, _, _ in profiles
        for trial in range(1, args.trials + 1)
    }
    with args.output.open("x") as out:
        for suite, fault, truth in cases:
            prior = saved.get(fault, {})
            if required.issubset(prior):
                for (profile, trial), row in prior.items():
                    if (profile, trial) in required:
                        out.write(
                            json.dumps({**row, "reused_from": str(args.resume_from)})
                            + "\n"
                        )
                        scores.setdefault((suite, profile), []).append(row["correct"])
                out.flush()
                continue
            with patch.dict(os.environ, RESOLVEAI_FAULT=fault), TestClient(app) as http:
                rid = http.post("/work").json()["request_id"]
                # Snapshot all sources once, including expensive CPU and network probes.
                values = {}
                for tool, (_, _, _) in TOOLS.items():
                    variants = {
                        "get_system_metrics": [
                            {"metric": m} for m in ("cpu", "memory", "disk")
                        ],
                        "check_dependency": [
                            {"name": n} for n in ("database", "engine", "storage")
                        ],
                        "measure_endpoint_latency": [
                            {"path": p} for p in ("/health", "/diagnostics/queue")
                        ],
                        "get_recent_logs": [{"request_id": rid}],
                    }.get(tool, [{}])
                    for params in variants:
                        values[tool, json.dumps(params, sort_keys=True)] = observe(
                            http, tool, params
                        )

                def replay(_, name, params):
                    schema = TOOLS[name][0]
                    parsed = schema.model_validate(params)
                    if name == "get_recent_logs":
                        rows = values[name, json.dumps({"request_id": rid})]["entries"]
                        return {
                            "entries": [
                                r
                                for r in rows
                                if (not parsed.level or parsed.level == r["level"])
                                and parsed.keyword.lower() in r["message"].lower()
                            ][-parsed.limit :]
                        }
                    return values[name, json.dumps(params, sort_keys=True)]

                for (profile, context, memory), trial in (
                    (p, t) for p in profiles for t in range(1, args.trials + 1)
                ):
                    row = dict(
                        profile=profile,
                        suite=suite,
                        trial=trial,
                        gate=args.gate,
                        case=fault,
                        expected=truth,
                        context=context,
                        memory=memory,
                        model=model,
                    )
                    try:
                        with patch("investigation.observe", replay):
                            report = investigate(
                                None,
                                client,
                                model,
                                rid,
                                allowed=(
                                    {"get_recent_logs", "measure_endpoint_latency"}
                                    if profile == "limited-tools"
                                    else None
                                ),
                                context=context,
                                diagnostic_first=profile == "context-diagnostic-first",
                                require_log_component=args.gate == "on",
                                memory=retrieve if memory else None,
                            )
                        row.update(report, correct=report["root_cause"] == truth)
                    except Exception as exc:
                        row.update(error=type(exc).__name__, correct=None)
                        if isinstance(exc, APIStatusError):
                            body = exc.body if isinstance(exc.body, dict) else {}
                            detail = body.get("error", body)
                            message = (
                                detail.get("message", "")
                                if isinstance(detail, dict)
                                else ""
                            )
                            row.update(
                                http_status=exc.status_code,
                                provider_message=str(message)[:500],
                                invalid_generation=invalid_generated_json(exc),
                                unexpected_tool_call=unexpected_generated_tool_call(
                                    exc
                                ),
                            )
                    out.write(json.dumps(row) + "\n")
                    out.flush()
                    if row.get("http_status") == 429:
                        raise SystemExit(
                            f"Groq rate limit persisted after retry handling. Partial results saved to "
                            f"{args.output}. Resume after the limit resets with --resume-from "
                            "and a fresh --output path."
                        )
                    if row.get("http_status") in (400, 401, 403, 404) and not (
                        row.get("invalid_generation") or row.get("unexpected_tool_call")
                    ):
                        raise SystemExit(
                            f"Groq rejected the request ({row['http_status']}): {row['provider_message']}. Run stopped; partial results saved to {args.output}."
                        )
                    scores.setdefault((suite, profile), []).append(row["correct"])
                    print(
                        fault, context, memory, row.get("root_cause", row.get("error"))
                    )

    for profile, matches in scores.items():
        current = sum(value is True for value in matches)
        print(
            profile,
            current,
            "/",
            sum(value is not None for value in matches),
            f"scored ({matches.count(None)} execution errors)",
        )


if __name__ == "__main__":
    main()
