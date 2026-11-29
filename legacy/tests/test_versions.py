import json
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from legacy.agent import diagnose
from legacy.evaluation.evaluate import score
from groq import RateLimitError
import httpx
from model_client import create_completion
from groq.types.chat import ChatCompletionMessage


def model_reply(content=None, tool_calls=None):
    message = ChatCompletionMessage(
        role="assistant",
        content=json.dumps(content) if content is not None else None,
        tool_calls=tool_calls,
    )
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def tool_call(name):
    return {"id": "call_" + name, "type": "function",
            "function": {"name": name, "arguments": "{}"}}


class VersionTests(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.api = self.client.chat.completions.create
        self.alert = {"endpoint": "POST /api/generate", "http_status": 500}
        self.trace = {"tool_calls": []}
        self.candidate = {
            "category": "application_error",
            "summary": "Style request timed out.",
            "evidence": ["The artwork log showed timeout of 1000ms exceeded."],
            "recommended_action": "Check style processing latency.",
        }

    @patch("legacy.agent.read_endpoint", return_value={"http_status": 200, "body": {
        "entries": [{"message": "timeout of 1000ms exceeded"}]
    }})
    def test_revision_can_collect_evidence_before_acceptance(self, read_endpoint):
        self.api.side_effect = [
            model_reply(self.candidate),
            model_reply({"verdict": "unsupported", "reason": "Need request logs.", "source_ids": ["alert"]}),
            model_reply(tool_calls=[tool_call("get_recent_logs")]),
            model_reply(self.candidate),
            model_reply({"verdict": "supported", "reason": "Log confirms timeout.", "source_ids": ["tool_1"]}),
        ]
        actual = diagnose(self.client, "test-model", self.alert, self.trace, verify=True)
        self.assertEqual(actual, self.candidate)
        read_endpoint.assert_called_once_with("/diagnostics/logs")
        self.assertEqual([review["supported"] for review in self.trace["verification"]], [False, True])
        reviewer_observations = json.loads(self.api.call_args.kwargs["messages"][1]["content"])["observations"]
        self.assertEqual(reviewer_observations["tool_1"]["endpoint"], "/diagnostics/logs")
        self.assertNotIn("tools", self.api.call_args.kwargs)

    def test_rejects_invented_sources_after_one_revision(self):
        false_review = model_reply({
            "verdict": "supported", "reason": "Test", "source_ids": ["invented"]
        })
        self.api.side_effect = [model_reply(self.candidate), false_review] * 2
        actual = diagnose(self.client, "test-model", self.alert, self.trace, verify=True)
        self.assertEqual(actual["category"], "unknown")
        self.assertEqual(self.api.call_count, 4)

    def test_scoring_requires_a_substantiated_signal(self):
        wrong_trace = {"diagnosis": self.candidate, "tool_calls": []}
        self.assertTrue(score("style-timeout", wrong_trace)["cause_match"])
        self.assertFalse(score("style-timeout", wrong_trace)["evidence_signal_match"])
        self.assertFalse(score("insufficient-evidence", wrong_trace)["category_match"])
        self.assertFalse(score("style-timeout", {"error": "model offline"})["completed"])

    @patch("model_client.time.sleep")
    def test_retries_using_groq_wait(self, sleep):
        response = httpx.Response(429, headers={"retry-after": "7"},
                                  request=httpx.Request("POST", "https://api.groq.com"))
        error = RateLimitError("Rate limited", response=response, body=None)
        self.api.side_effect = [error, model_reply(self.candidate)]
        create_completion(self.client, model="test-model")
        self.assertEqual(self.api.call_count, 2)
        sleep.assert_called_once_with(7)

    @patch("model_client.time.sleep")
    def test_review_rate_limit_stays_an_execution_failure(self, sleep):
        response = httpx.Response(429, headers={"retry-after": "3600"},
                                  request=httpx.Request("POST", "https://api.groq.com"))
        error = RateLimitError("Rate limited", response=response, body=None)
        self.api.side_effect = [model_reply(self.candidate), error]
        with self.assertRaises(RateLimitError):
            diagnose(self.client, "test-model", self.alert, self.trace, verify=True)
        sleep.assert_not_called()

    def test_v2_keeps_direct_diagnosis(self):
        self.api.return_value = model_reply(self.candidate)
        self.assertEqual(diagnose(self.client, "test-model", self.alert, self.trace), self.candidate)
        self.assertEqual(self.api.call_count, 1)
        self.assertNotIn("verification", self.trace)


if __name__ == "__main__":
    unittest.main()
