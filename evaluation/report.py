"""Generate Markdown from recorded evaluation rows."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from math import ceil, sqrt
from pathlib import Path
from statistics import mean


def wilson(right: int, total: int) -> tuple[float, float] | None:
    if not total:
        return None
    z = 1.959963984540054
    p = right / total
    scale = 1 + z * z / total
    center = (p + z * z / (2 * total)) / scale
    radius = z * sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / scale
    return max(0, center - radius), min(1, center + radius)


def failure_reason(row: dict) -> str:
    if row.get("invalid_generation"):
        return "Invalid JSON"
    if row.get("error"):
        return row["error"]
    reasons = {
        "invalid_decision": "Response failed decision validation",
        "tool_not_available": "Selected tool unavailable",
        "conclusion_before_diagnostic": "Concluded before diagnostic",
        "tool_budget": "Tool budget exhausted",
        "duplicate_hypotheses": "Duplicate hypotheses",
    }
    if row.get("stop_reason") in reasons:
        return reasons[row["stop_reason"]]
    verification = row.get("verification") or {}
    if (
        row.get("proposed_cause") == row["expected"]
        and verification.get("probe_supported")
        and verification.get("require_log_component")
        and not verification.get("matching_error_log")
    ):
        return "Matching component log required"
    if any(
        "error" in e["result"] and "reachable" not in e["result"]
        for e in row.get("evidence", [])
    ):
        return "Diagnostic error observed"
    if verification.get("probe_supported") is False:
        return "Probe did not confirm proposal"
    return "Requires trace review"


def render(rows: list[dict]) -> tuple[str, str]:
    groups = defaultdict(dict)
    failures = [
        "| Suite | Gate | Profile | Case | Trial | Expected | Reported | Observation |",
        "|---|---|---|---|---:|---|---|---|",
    ]
    reasons = Counter()
    for row in rows:
        key = tuple(
            row.get(k, default)
            for k, default in (
                ("suite", "base"),
                ("gate", "on"),
                ("profile", "unknown"),
                ("model", "unknown"),
            )
        )
        identity = (row["case"], row.get("trial", 1))
        if identity in groups[key]:
            raise ValueError(f"Duplicate result for {key}, {identity}")
        groups[key][identity] = row
        if row.get("correct") is not True:
            reason = failure_reason(row)
            reasons[reason] += 1
            failures.append(
                "| "
                + " | ".join(
                    map(
                        str,
                        (
                            *key[:3],
                            *identity,
                            row["expected"],
                            row.get("root_cause", row.get("error", "unscored")),
                            reason,
                        ),
                    )
                )
                + " |"
            )
    stats = [
        "| Suite | Gate | Profile | Model | Correct / scored | Accuracy | 95% Wilson | Errors | Mean tokens | P95 tokens | Mean calls | Follow-up attempted / scored | Mean latency (ms) |",
        "|---|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    agreement = [
        "| Suite | Gate | Profile | Model | Case | Most common result | Agreement |",
        "|---|---|---|---|---|---|---|",
    ]
    comparisons = [
        "| Suite | Model | A | B | Paired scored cases | A only correct | B only correct | Wilson intervals |",
        "|---|---|---|---|---:|---:|---:|---|",
    ]
    intervals = {}
    case_scores = {}
    for key, group in sorted(groups.items()):
        valid = [r for r in group.values() if isinstance(r.get("correct"), bool)]
        right = sum(r["correct"] for r in valid)
        ci = intervals[key] = wilson(right, len(valid))

        def values(field):
            return sorted(r[field] for r in valid if r.get(field) is not None)

        def average(field):
            data = values(field)
            return f"{mean(data):.1f}" if data else "—"

        tokens = values("tokens")
        stats.append(
            "| "
            + " | ".join(
                (
                    *key,
                    f"{right}/{len(valid)}",
                    f"{right/len(valid):.1%}" if valid else "—",
                    f"{ci[0]:.1%}–{ci[1]:.1%}" if ci else "—",
                    str(len(group) - len(valid)),
                    average("tokens"),
                    str(tokens[ceil(0.95 * len(tokens)) - 1]) if tokens else "—",
                    average("tool_calls"),
                    (
                        f"{sum(r['tool_calls'] > 1 for r in valid if 'tool_calls' in r)}/{len(valid)}"
                        if valid and all("tool_calls" in r for r in valid)
                        else "—"
                    ),
                    average("latency_ms"),
                )
            )
            + " |"
        )
        case_scores[key] = {}
        for case in sorted({case for case, _ in group}):
            attempts = [r for (name, _), r in group.items() if name == case]
            results = Counter(r["root_cause"] for r in attempts if "root_cause" in r)
            if results:
                name, count = results.most_common(1)[0]
                agreement.append(
                    "| "
                    + " | ".join((*key, case, name, f"{count}/{len(attempts)}"))
                    + " |"
                )
            if all(isinstance(r.get("correct"), bool) for r in attempts):
                case_scores[key][case] = (
                    len(attempts),
                    sum(r["correct"] for r in attempts) > len(attempts) / 2,
                )
    for a, b in combinations(sorted(groups), 2):
        if (a[0], a[3]) != (b[0], b[3]):
            continue
        left, right = case_scores[a], case_scores[b]
        paired = [c for c in left.keys() & right.keys() if left[c][0] == right[c][0]]
        l, r = intervals[a], intervals[b]
        overlap = (
            "Overlap"
            if l and r and l[0] <= r[1] and r[0] <= l[1]
            else "Disjoint" if l and r else "Unavailable"
        )
        comparisons.append(
            f"| {a[0]} | {a[3]} | {a[2]} ({a[1]}) | {b[2]} ({b[1]}) | {len(paired)} | "
            f"{sum(left[c][1] and not right[c][1] for c in paired)} | "
            f"{sum(right[c][1] and not left[c][1] for c in paired)} | {overlap} |"
        )
    table = "\n".join(failures)
    failure_doc = (
        "# Failure analysis\n\n"
        + (
            "\n".join(
                f"- {reason} ({count})" for reason, count in sorted(reasons.items())
            )
            or "No failures in the supplied results."
        )
        + "\n\n"
        + table
        + "\n"
    )
    report = "\n".join(
        [
            "# ResolveAI evaluation",
            "",
            *stats,
            "",
            "## Per-case agreement",
            "",
            *agreement,
            "",
            "## Paired case outcomes",
            "",
            "A case is correct when a strict majority of its trials is correct. Pairing uses scored cases with equal trial counts.",
            "",
            *comparisons,
            "",
            "## Failed attempts",
            "",
            table,
            "",
            "## Interpretation",
            "",
            "Accuracy uses scored trials. Execution errors are shown separately. Wilson intervals are descriptive because repeated trials share case observations. Overlapping intervals support no ranking claim here.",
            "",
        ]
    )
    return report, failure_doc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--output", type=Path, default=Path("RESULTS.md"))
    parser.add_argument("--failures", type=Path, default=Path("FAILURES.md"))
    args = parser.parse_args()
    rows = [
        json.loads(line)
        for path in args.inputs
        for line in path.read_text().splitlines()
        if line.strip()
    ]
    results, failures = render(rows)
    args.output.write_text(results)
    args.failures.write_text(failures)


if __name__ == "__main__":
    main()
