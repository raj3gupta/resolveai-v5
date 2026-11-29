"""Retry Groq requests when the provider asks the client to slow down."""

import math
import sys
import time

from groq import BadRequestError, RateLimitError


def create_completion(client, **options):
    fallback_delays = (15, 45)
    for fallback in (*fallback_delays, None):
        try:
            return client.chat.completions.create(**options)
        except RateLimitError as error:
            if fallback is None:
                raise
            try:
                delay = float(error.response.headers.get("retry-after", ""))
            except ValueError:
                delay = fallback
            if not math.isfinite(delay) or delay < 0:
                delay = fallback
            if delay > 60:
                raise
            delay = max(1, delay)
            print(
                f"Groq rate limit. Retrying in {delay:g} seconds.",
                file=sys.stderr,
                flush=True,
            )
            time.sleep(delay)


def invalid_generated_json(error):
    body = error.body if isinstance(error.body, dict) else {}
    detail = body.get("error", body)
    return isinstance(detail, dict) and (
        detail.get("code") == "json_validate_failed"
        or "failed to validate json" in str(detail.get("message", "")).lower()
    )


def unexpected_generated_tool_call(error):
    body = error.body if isinstance(error.body, dict) else {}
    detail = body.get("error", body)
    return isinstance(detail, dict) and (
        "tool choice is none, but model called a tool"
        in str(detail.get("message", "")).lower()
    )


def decision_completion(client, **options):
    try:
        return create_completion(client, **options)
    except BadRequestError as error:
        if not (invalid_generated_json(error) or unexpected_generated_tool_call(error)):
            raise
    messages = [
        *options["messages"],
        {
            "role": "user",
            "content": "Return a single valid JSON object. Use double-quoted keys and values, no Markdown and no text after the object.",
        },
    ]
    return create_completion(client, **{**options, "messages": messages})
