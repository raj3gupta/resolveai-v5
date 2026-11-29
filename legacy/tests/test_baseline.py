import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from groq.types.chat import ChatCompletionMessage

from legacy.agent import MAX_TOOL_ROUNDS, diagnose
from legacy.monitor import build_alert
from legacy.service import create_app


class ServiceTests(unittest.TestCase):
    def test_each_scenario_matches_ground_truth(self):
        path = Path(__file__).resolve().parents[1] / "evaluation" / "ground_truth.json"
        scenarios = json.loads(path.read_text())
        for scenario, expected in scenarios.items():
            with self.subTest(scenario=scenario), TestClient(create_app(scenario)) as client:
                probe = client.get("/items")
                alert = build_alert({"http_status": probe.status_code})
                self.assertEqual(alert["http_status"], expected["http_status"])
                self.assertEqual(probe.status_code, expected["http_status"])
                self.assertEqual(client.get("/health").json(), {"status": "alive"})
                database = client.get("/diagnostics/database").json()
                self.assertEqual(database["reachable"], expected["database_reachable"])
                logs = client.get("/diagnostics/logs").json()["entries"]
                self.assertEqual(logs[-1]["operation"], "GET /items")
                expected_message = {
                    "healthy": "Request succeeded",
                    "db-down": "OperationalError",
                    "api-error": "KeyError",
                }[scenario]
                self.assertIn(expected_message, logs[-1]["message"])


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.complete = self.client.chat.completions.create
        self.trace = {"tool_calls": []}
        self.tool_request = self.reply(
            tool_calls=[{
                "id": "test_call",
                "type": "function",
                "function": {"name": "check_database", "arguments": "{}"},
            }]
        )
        self.diagnosis = {
            "category": "database_failure",
            "summary": "SQLite could not be opened",
            "evidence": ["check_database reported reachable=false"],
            "recommended_action": "Check the SQLite file path",
        }

    def reply(self, **fields):
        message = ChatCompletionMessage(role="assistant", **fields)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    @patch("legacy.agent.read_endpoint", return_value={"body": {"reachable": False}})
    def test_agent_returns_tool_evidence_to_model_and_saves_it(self, read_endpoint):
        self.complete.side_effect = [
            self.tool_request, self.reply(content=json.dumps(self.diagnosis))
        ]
        result = diagnose(self.client, "test-model", {"http_status": 503}, self.trace)
        self.assertEqual(result, self.diagnosis)
        read_endpoint.assert_called_once_with("/diagnostics/database")
        self.assertEqual(self.trace["tool_calls"][0]["result"], read_endpoint.return_value)
        messages = self.complete.call_args.kwargs["messages"]
        self.assertEqual(messages[-1]["tool_call_id"], "test_call")
        self.assertEqual(json.loads(messages[-1]["content"]), read_endpoint.return_value)

    @patch("legacy.agent.read_endpoint", return_value={"body": {"reachable": False}})
    def test_last_request_disables_tools(self, read_endpoint):
        self.complete.side_effect = [self.tool_request] * MAX_TOOL_ROUNDS + [
            self.reply(content=json.dumps(self.diagnosis))
        ]
        diagnose(self.client, "test-model", {"http_status": 503}, self.trace)
        self.assertEqual(read_endpoint.call_count, MAX_TOOL_ROUNDS)
        self.assertEqual(self.complete.call_count, MAX_TOOL_ROUNDS + 1)
        self.assertNotIn("tools", self.complete.call_args.kwargs)

    def test_invalid_diagnosis_is_rejected(self):
        self.complete.return_value = self.reply(content='{"category":"made_up"}')
        with self.assertRaises(ValueError):
            diagnose(self.client, "test-model", {}, self.trace)


if __name__ == "__main__":
    unittest.main()
