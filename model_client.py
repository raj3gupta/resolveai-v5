"""Retry Groq requests when the provider asks the client to slow down."""

import math
import sys
import time

from groq import RateLimitError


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
            print(f"Groq rate limit. Retrying in {delay:g} seconds.", file=sys.stderr, flush=True)
            time.sleep(delay)
