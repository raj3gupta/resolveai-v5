"""Score V5 recovery proposals on saved diagnoses without executing a repair."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys

from dotenv import load_dotenv
from groq import Groq, GroqError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from recovery_planner import plan_and_recover
from evaluation.replay_incidents import diagnose, read_snapshot, DEFAULT_MODEL


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    runs = ROOT / "eval-runs"
    parser.add_argument("--artwork", type=Path, default=runs / "twenty-case-comparison")
    parser.add_argument("--incidents", type=Path, default=runs / "thirty-incident-replays-20261128-154412")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    load_dotenv()
    client = Groq(timeout=30, max_retries=0) if os.getenv("GROQ_API_KEY") else None
    rows = []
    for source, directory, version in [
        ("artwork_ground_truth", args.artwork, "v3"), ("incident_replays", args.incidents, "v4")
    ]:
        cases = json.loads(Path(__file__).with_name(source + ".json").read_text())
        for name, case in cases.items():
            trace = json.loads((directory / f"{version}-{name}.json").read_text())
            selected = None
            reason = "Missing diagnosis"
            if not trace.get("diagnosis") and source == "incident_replays" and client:
                trace = {"alert": case["alert"], "tool_calls": [], "model": trace.get("model") or DEFAULT_MODEL}
                try:
                    trace["diagnosis"] = diagnose(
                        client, trace["model"], trace["alert"], trace, verify=True, deep=True,
                        reader=lambda endpoint: read_snapshot(case, endpoint),
                    )
                except (GroqError, ValueError) as error:
                    reason = type(error).__name__
            if trace.get("diagnosis"):
                metrics = next((c["result"]["body"] for c in trace["tool_calls"]
                                if c["name"] == "get_engine_metrics" and c["result"]["http_status"] == 200), {})
                # These snapshots do not include a live engine readiness probe.
                result = plan_and_recover(client, trace["model"], trace, None, None,
                                          lambda rid: (metrics, False), approve=lambda _: "no")
                reason = result.get("reason", result["status"])
                selected = result.get("selected_tool")
                if selected is None and reason in (
                    "Missing request identifier.", "No verified actionable application failure.",
                    "Insufficient request-level evidence for recovery.",
                    "No recovery tool has the required evidence."
                ):
                    selected = "no_action"
            expected = case["expected_recovery_tool"]
            rows.append(dict(case=name, expected=expected, selected=selected, reason=reason,
                             outcome="unscored" if selected is None else
                             "match" if selected == expected else "miss"))
    counts = dict(Counter(r["outcome"] for r in rows))
    with args.output.open("x") as out:
        json.dump(dict(counts=counts, cases=rows), out, indent=2)
    print(counts)


if __name__ == "__main__":
    main()
