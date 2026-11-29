import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from evaluation.incident_dev import HARD_CASES, main
from evaluation.report import wilson
from incident_lab import app
from investigation import PROBES, observe, verify_candidate
from test_investigation import reply


class HardCases(unittest.TestCase):
    def test_fault_signatures(self):
        components = {
            "compound-db-cpu": "database",
            "compound-config-queue": "queue",
            "noisy-logs": "database",
            "redacted-log": "application",
        }
        for fault, cause in HARD_CASES.items():
            with self.subTest(fault=fault), patch.dict(
                os.environ, RESOLVEAI_FAULT=fault
            ), TestClient(app) as http:
                work = http.post("/work")
                rid = work.json()["request_id"]
                self.assertEqual(work.status_code, 200 if cause == "healthy" else 503)
                collect = lambda name, args: observe(http, name, args)
                logs = collect("get_recent_logs", {"request_id": rid})
                self.assertEqual(len(logs["entries"]), 1)
                row = logs["entries"][0]
                if fault in components:
                    self.assertEqual(row["component"], components[fault])
                if cause in PROBES:
                    name, args, supports = PROBES[cause]
                    self.assertTrue(supports(collect(name, args)))
                if fault in ("compound-db-cpu", "compound-config-queue"):
                    alternate = (
                        "cpu_pressure"
                        if fault == "compound-db-cpu"
                        else "deadline_regression"
                    )
                    name, args, supports = PROBES[alternate]
                    self.assertTrue(supports(collect(name, args)))
                if fault == "noisy-logs":
                    self.assertGreaterEqual(
                        len(collect("get_recent_logs", {"level": "ERROR"})["entries"]),
                        21,
                    )
                if fault == "stale-error":
                    self.assertEqual(
                        collect("get_recent_logs", {"level": "ERROR"})["entries"], []
                    )
                    self.assertEqual(
                        len(
                            collect(
                                "get_recent_logs",
                                {"level": "ERROR", "since_minutes": 120},
                            )["entries"]
                        ),
                        1,
                    )
                if fault == "degraded-not-failing":
                    self.assertGreaterEqual(
                        collect("check_dependency", {"name": "engine"})["ms"], 150
                    )
                if fault == "redacted-log":
                    self.assertEqual(row["message"], "request failed")
                    self.assertEqual(
                        verify_candidate(cause, logs, collect, True)[0], "unknown"
                    )
                    self.assertEqual(
                        verify_candidate(cause, logs, collect, False)[0], cause
                    )

    def test_evaluator_never_sends_ground_truth(self):
        model = MagicMock()
        completion = model.chat.completions.create
        completion.return_value = reply(cause="unknown")
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp, "run.jsonl")
            with patch(
                "evaluation.incident_dev.CASES", {"healthy": "PRIVATE_TRUTH_SENTINEL"}
            ), patch("evaluation.incident_dev.Groq", return_value=model), patch.object(
                sys, "argv", ["incident_dev", "--trials", "1", "--output", str(output)]
            ):
                main()
            self.assertTrue(completion.called)
            self.assertNotIn("PRIVATE_TRUTH_SENTINEL", str(completion.call_args_list))
            self.assertIn("PRIVATE_TRUTH_SENTINEL", output.read_text())

    def test_wilson(self):
        low, high = wilson(5, 10)
        self.assertAlmostEqual(low, 0.236593, places=6)
        self.assertAlmostEqual(high, 0.763407, places=6)
        self.assertIsNone(wilson(0, 0))

    def test_report_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture, results, failures = [
                Path(tmp, p) for p in ("run", "results", "failures")
            ]
            row = dict(
                case="redacted-log",
                suite="hard",
                gate="on",
                profile="context",
                trial=1,
                expected="database_unreachable",
                root_cause="unknown",
                correct=False,
                tokens=100,
            )
            fixture.write_text(json.dumps(row) + "\n")
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "evaluation.report",
                    str(fixture),
                    "--output",
                    str(results),
                    "--failures",
                    str(failures),
                ],
                check=True,
            )
            self.assertIn("0/1", results.read_text())
            self.assertIn("database_unreachable | unknown", failures.read_text())
