# ResolveAI evaluation

| Suite | Gate | Profile | Model | Correct / scored | Accuracy | 95% Wilson | Errors | Mean tokens | P95 tokens | Mean calls | Mean latency (ms) |
|---|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|
| base | off | all-tools | openai/gpt-oss-20b | 0/0 | — | — | 33 | — | — | — | — |
| base | off | context | openai/gpt-oss-20b | 0/0 | — | — | 33 | — | — | — | — |
| base | off | limited-tools | openai/gpt-oss-20b | 0/0 | — | — | 33 | — | — | — | — |
| base | on | all-tools | openai/gpt-oss-20b | 2/4 | 50.0% | 15.0%–85.0% | 29 | 10028.5 | 15936 | 5.2 | 42922.2 |
| base | on | context | openai/gpt-oss-20b | 2/3 | 66.7% | 20.8%–93.9% | 30 | 3139.3 | 3842 | 2.3 | 11580.9 |
| base | on | limited-tools | openai/gpt-oss-20b | 6/6 | 100.0% | 61.0%–100.0% | 27 | 7091.0 | 13698 | 5.0 | 21656.3 |
| hard | off | all-tools | openai/gpt-oss-20b | 0/0 | — | — | 18 | — | — | — | — |
| hard | off | context | openai/gpt-oss-20b | 0/0 | — | — | 18 | — | — | — | — |
| hard | off | limited-tools | openai/gpt-oss-20b | 0/0 | — | — | 18 | — | — | — | — |
| hard | on | all-tools | openai/gpt-oss-120b | 0/6 | 0.0% | 0.0%–39.0% | 0 | 1710.3 | 1790 | 1.0 | 3685.9 |
| hard | on | all-tools | openai/gpt-oss-20b | 0/0 | — | — | 18 | — | — | — | — |
| hard | on | context | openai/gpt-oss-120b | 0/6 | 0.0% | 0.0%–39.0% | 0 | 1694.7 | 1951 | 1.0 | 4445.0 |
| hard | on | context | openai/gpt-oss-20b | 0/0 | — | — | 18 | — | — | — | — |
| hard | on | limited-tools | openai/gpt-oss-120b | 0/6 | 0.0% | 0.0%–39.0% | 0 | 1477.3 | 1653 | 1.0 | 3263.7 |
| hard | on | limited-tools | openai/gpt-oss-20b | 0/0 | — | — | 18 | — | — | — | — |

## Per-case agreement

| Suite | Gate | Profile | Model | Case | Most common result | Agreement |
|---|---|---|---|---|---|---|
| base | on | all-tools | openai/gpt-oss-20b | db-unreachable | database_unreachable | 1/3 |
| base | on | all-tools | openai/gpt-oss-20b | healthy | unknown | 2/3 |
| base | on | context | openai/gpt-oss-20b | healthy | healthy | 2/3 |
| base | on | limited-tools | openai/gpt-oss-20b | db-unreachable | database_unreachable | 3/3 |
| base | on | limited-tools | openai/gpt-oss-20b | healthy | healthy | 3/3 |
| hard | on | all-tools | openai/gpt-oss-120b | compound-config-queue | unknown | 1/1 |
| hard | on | all-tools | openai/gpt-oss-120b | compound-db-cpu | unknown | 1/1 |
| hard | on | all-tools | openai/gpt-oss-120b | degraded-not-failing | unknown | 1/1 |
| hard | on | all-tools | openai/gpt-oss-120b | noisy-logs | unknown | 1/1 |
| hard | on | all-tools | openai/gpt-oss-120b | redacted-log | unknown | 1/1 |
| hard | on | all-tools | openai/gpt-oss-120b | stale-error | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | compound-config-queue | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | compound-db-cpu | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | degraded-not-failing | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | noisy-logs | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | redacted-log | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | stale-error | unknown | 1/1 |
| hard | on | limited-tools | openai/gpt-oss-120b | compound-config-queue | unknown | 1/1 |
| hard | on | limited-tools | openai/gpt-oss-120b | compound-db-cpu | unknown | 1/1 |
| hard | on | limited-tools | openai/gpt-oss-120b | degraded-not-failing | unknown | 1/1 |
| hard | on | limited-tools | openai/gpt-oss-120b | noisy-logs | unknown | 1/1 |
| hard | on | limited-tools | openai/gpt-oss-120b | redacted-log | unknown | 1/1 |
| hard | on | limited-tools | openai/gpt-oss-120b | stale-error | unknown | 1/1 |

## Paired case outcomes

A case is correct when a strict majority of its trials is correct. Pairing uses scored cases with equal trial counts.

| Suite | Model | A | B | Paired scored cases | A only correct | B only correct | Wilson intervals |
|---|---|---|---|---:|---:|---:|---|
| base | openai/gpt-oss-20b | all-tools (off) | context (off) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | all-tools (off) | limited-tools (off) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | all-tools (off) | all-tools (on) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | all-tools (off) | context (on) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | all-tools (off) | limited-tools (on) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | context (off) | limited-tools (off) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | context (off) | all-tools (on) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | context (off) | context (on) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | context (off) | limited-tools (on) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | limited-tools (off) | all-tools (on) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | limited-tools (off) | context (on) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | limited-tools (off) | limited-tools (on) | 0 | 0 | 0 | Unavailable |
| base | openai/gpt-oss-20b | all-tools (on) | context (on) | 1 | 0 | 1 | Overlap |
| base | openai/gpt-oss-20b | all-tools (on) | limited-tools (on) | 1 | 0 | 1 | Overlap |
| base | openai/gpt-oss-20b | context (on) | limited-tools (on) | 1 | 0 | 0 | Overlap |
| hard | openai/gpt-oss-20b | all-tools (off) | context (off) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | all-tools (off) | limited-tools (off) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | all-tools (off) | all-tools (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | all-tools (off) | context (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | all-tools (off) | limited-tools (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | context (off) | limited-tools (off) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | context (off) | all-tools (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | context (off) | context (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | context (off) | limited-tools (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | limited-tools (off) | all-tools (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | limited-tools (off) | context (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | limited-tools (off) | limited-tools (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-120b | all-tools (on) | context (on) | 6 | 0 | 0 | Overlap |
| hard | openai/gpt-oss-120b | all-tools (on) | limited-tools (on) | 6 | 0 | 0 | Overlap |
| hard | openai/gpt-oss-20b | all-tools (on) | context (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-20b | all-tools (on) | limited-tools (on) | 0 | 0 | 0 | Unavailable |
| hard | openai/gpt-oss-120b | context (on) | limited-tools (on) | 6 | 0 | 0 | Overlap |
| hard | openai/gpt-oss-20b | context (on) | limited-tools (on) | 0 | 0 | 0 | Unavailable |

## Failed attempts

| Suite | Gate | Profile | Case | Trial | Expected | Reported | Observation |
|---|---|---|---|---:|---|---|---|
| base | off | limited-tools | healthy | 1 | healthy | RateLimitError | RateLimitError |
| base | off | limited-tools | healthy | 2 | healthy | RateLimitError | RateLimitError |
| base | off | limited-tools | healthy | 3 | healthy | RateLimitError | RateLimitError |
| base | off | all-tools | healthy | 1 | healthy | RateLimitError | RateLimitError |
| base | off | all-tools | healthy | 2 | healthy | RateLimitError | RateLimitError |
| base | off | all-tools | healthy | 3 | healthy | RateLimitError | RateLimitError |
| base | off | context | healthy | 1 | healthy | RateLimitError | RateLimitError |
| base | off | context | healthy | 2 | healthy | RateLimitError | RateLimitError |
| base | off | context | healthy | 3 | healthy | RateLimitError | RateLimitError |
| base | off | limited-tools | db-unreachable | 1 | database_unreachable | RateLimitError | RateLimitError |
| base | off | limited-tools | db-unreachable | 2 | database_unreachable | RateLimitError | RateLimitError |
| base | off | limited-tools | db-unreachable | 3 | database_unreachable | RateLimitError | RateLimitError |
| base | off | all-tools | db-unreachable | 1 | database_unreachable | RateLimitError | RateLimitError |
| base | off | all-tools | db-unreachable | 2 | database_unreachable | RateLimitError | RateLimitError |
| base | off | all-tools | db-unreachable | 3 | database_unreachable | RateLimitError | RateLimitError |
| base | off | context | db-unreachable | 1 | database_unreachable | RateLimitError | RateLimitError |
| base | off | context | db-unreachable | 2 | database_unreachable | RateLimitError | RateLimitError |
| base | off | context | db-unreachable | 3 | database_unreachable | RateLimitError | RateLimitError |
| base | off | limited-tools | slow-upstream | 1 | engine_slow | RateLimitError | RateLimitError |
| base | off | limited-tools | slow-upstream | 2 | engine_slow | RateLimitError | RateLimitError |
| base | off | limited-tools | slow-upstream | 3 | engine_slow | RateLimitError | RateLimitError |
| base | off | all-tools | slow-upstream | 1 | engine_slow | RateLimitError | RateLimitError |
| base | off | all-tools | slow-upstream | 2 | engine_slow | RateLimitError | RateLimitError |
| base | off | all-tools | slow-upstream | 3 | engine_slow | RateLimitError | RateLimitError |
| base | off | context | slow-upstream | 1 | engine_slow | RateLimitError | RateLimitError |
| base | off | context | slow-upstream | 2 | engine_slow | RateLimitError | RateLimitError |
| base | off | context | slow-upstream | 3 | engine_slow | RateLimitError | RateLimitError |
| base | off | limited-tools | upstream-down | 1 | engine_down | RateLimitError | RateLimitError |
| base | off | limited-tools | upstream-down | 2 | engine_down | RateLimitError | RateLimitError |
| base | off | limited-tools | upstream-down | 3 | engine_down | RateLimitError | RateLimitError |
| base | off | all-tools | upstream-down | 1 | engine_down | RateLimitError | RateLimitError |
| base | off | all-tools | upstream-down | 2 | engine_down | RateLimitError | RateLimitError |
| base | off | all-tools | upstream-down | 3 | engine_down | RateLimitError | RateLimitError |
| base | off | context | upstream-down | 1 | engine_down | RateLimitError | RateLimitError |
| base | off | context | upstream-down | 2 | engine_down | RateLimitError | RateLimitError |
| base | off | context | upstream-down | 3 | engine_down | RateLimitError | RateLimitError |
| base | off | limited-tools | bad-config | 1 | bad_config | RateLimitError | RateLimitError |
| base | off | limited-tools | bad-config | 2 | bad_config | RateLimitError | RateLimitError |
| base | off | limited-tools | bad-config | 3 | bad_config | RateLimitError | RateLimitError |
| base | off | all-tools | bad-config | 1 | bad_config | RateLimitError | RateLimitError |
| base | off | all-tools | bad-config | 2 | bad_config | RateLimitError | RateLimitError |
| base | off | all-tools | bad-config | 3 | bad_config | RateLimitError | RateLimitError |
| base | off | context | bad-config | 1 | bad_config | RateLimitError | RateLimitError |
| base | off | context | bad-config | 2 | bad_config | RateLimitError | RateLimitError |
| base | off | context | bad-config | 3 | bad_config | RateLimitError | RateLimitError |
| base | off | limited-tools | readonly-output | 1 | output_readonly | RateLimitError | RateLimitError |
| base | off | limited-tools | readonly-output | 2 | output_readonly | RateLimitError | RateLimitError |
| base | off | limited-tools | readonly-output | 3 | output_readonly | RateLimitError | RateLimitError |
| base | off | all-tools | readonly-output | 1 | output_readonly | RateLimitError | RateLimitError |
| base | off | all-tools | readonly-output | 2 | output_readonly | RateLimitError | RateLimitError |
| base | off | all-tools | readonly-output | 3 | output_readonly | RateLimitError | RateLimitError |
| base | off | context | readonly-output | 1 | output_readonly | RateLimitError | RateLimitError |
| base | off | context | readonly-output | 2 | output_readonly | RateLimitError | RateLimitError |
| base | off | context | readonly-output | 3 | output_readonly | RateLimitError | RateLimitError |
| base | off | limited-tools | high-cpu | 1 | cpu_pressure | RateLimitError | RateLimitError |
| base | off | limited-tools | high-cpu | 2 | cpu_pressure | RateLimitError | RateLimitError |
| base | off | limited-tools | high-cpu | 3 | cpu_pressure | RateLimitError | RateLimitError |
| base | off | all-tools | high-cpu | 1 | cpu_pressure | RateLimitError | RateLimitError |
| base | off | all-tools | high-cpu | 2 | cpu_pressure | RateLimitError | RateLimitError |
| base | off | all-tools | high-cpu | 3 | cpu_pressure | RateLimitError | RateLimitError |
| base | off | context | high-cpu | 1 | cpu_pressure | RateLimitError | RateLimitError |
| base | off | context | high-cpu | 2 | cpu_pressure | RateLimitError | RateLimitError |
| base | off | context | high-cpu | 3 | cpu_pressure | RateLimitError | RateLimitError |
| base | off | limited-tools | memory-pressure | 1 | memory_pressure | RateLimitError | RateLimitError |
| base | off | limited-tools | memory-pressure | 2 | memory_pressure | RateLimitError | RateLimitError |
| base | off | limited-tools | memory-pressure | 3 | memory_pressure | RateLimitError | RateLimitError |
| base | off | all-tools | memory-pressure | 1 | memory_pressure | RateLimitError | RateLimitError |
| base | off | all-tools | memory-pressure | 2 | memory_pressure | RateLimitError | RateLimitError |
| base | off | all-tools | memory-pressure | 3 | memory_pressure | RateLimitError | RateLimitError |
| base | off | context | memory-pressure | 1 | memory_pressure | RateLimitError | RateLimitError |
| base | off | context | memory-pressure | 2 | memory_pressure | RateLimitError | RateLimitError |
| base | off | context | memory-pressure | 3 | memory_pressure | RateLimitError | RateLimitError |
| base | off | limited-tools | bad-deployment | 1 | deadline_regression | RateLimitError | RateLimitError |
| base | off | limited-tools | bad-deployment | 2 | deadline_regression | RateLimitError | RateLimitError |
| base | off | limited-tools | bad-deployment | 3 | deadline_regression | RateLimitError | RateLimitError |
| base | off | all-tools | bad-deployment | 1 | deadline_regression | RateLimitError | RateLimitError |
| base | off | all-tools | bad-deployment | 2 | deadline_regression | RateLimitError | RateLimitError |
| base | off | all-tools | bad-deployment | 3 | deadline_regression | RateLimitError | RateLimitError |
| base | off | context | bad-deployment | 1 | deadline_regression | RateLimitError | RateLimitError |
| base | off | context | bad-deployment | 2 | deadline_regression | RateLimitError | RateLimitError |
| base | off | context | bad-deployment | 3 | deadline_regression | RateLimitError | RateLimitError |
| base | off | limited-tools | queue-backlog | 1 | queue_backlog | RateLimitError | RateLimitError |
| base | off | limited-tools | queue-backlog | 2 | queue_backlog | RateLimitError | RateLimitError |
| base | off | limited-tools | queue-backlog | 3 | queue_backlog | RateLimitError | RateLimitError |
| base | off | all-tools | queue-backlog | 1 | queue_backlog | RateLimitError | RateLimitError |
| base | off | all-tools | queue-backlog | 2 | queue_backlog | RateLimitError | RateLimitError |
| base | off | all-tools | queue-backlog | 3 | queue_backlog | RateLimitError | RateLimitError |
| base | off | context | queue-backlog | 1 | queue_backlog | RateLimitError | RateLimitError |
| base | off | context | queue-backlog | 2 | queue_backlog | RateLimitError | RateLimitError |
| base | off | context | queue-backlog | 3 | queue_backlog | RateLimitError | RateLimitError |
| base | off | limited-tools | expired-credentials | 1 | credential_expired | RateLimitError | RateLimitError |
| base | off | limited-tools | expired-credentials | 2 | credential_expired | RateLimitError | RateLimitError |
| base | off | limited-tools | expired-credentials | 3 | credential_expired | RateLimitError | RateLimitError |
| base | off | all-tools | expired-credentials | 1 | credential_expired | RateLimitError | RateLimitError |
| base | off | all-tools | expired-credentials | 2 | credential_expired | RateLimitError | RateLimitError |
| base | off | all-tools | expired-credentials | 3 | credential_expired | RateLimitError | RateLimitError |
| base | off | context | expired-credentials | 1 | credential_expired | RateLimitError | RateLimitError |
| base | off | context | expired-credentials | 2 | credential_expired | RateLimitError | RateLimitError |
| base | off | context | expired-credentials | 3 | credential_expired | RateLimitError | RateLimitError |
| base | on | all-tools | healthy | 1 | healthy | unknown | Concluded before diagnostic |
| base | on | all-tools | healthy | 2 | healthy | unknown | Tool budget exhausted |
| base | on | context | healthy | 2 | healthy | unknown | Concluded before diagnostic |
| base | on | all-tools | db-unreachable | 2 | database_unreachable | RateLimitError | RateLimitError |
| base | on | all-tools | db-unreachable | 3 | database_unreachable | RateLimitError | RateLimitError |
| base | on | context | db-unreachable | 1 | database_unreachable | RateLimitError | RateLimitError |
| base | on | context | db-unreachable | 2 | database_unreachable | RateLimitError | RateLimitError |
| base | on | context | db-unreachable | 3 | database_unreachable | RateLimitError | RateLimitError |
| base | on | limited-tools | slow-upstream | 1 | engine_slow | RateLimitError | RateLimitError |
| base | on | limited-tools | slow-upstream | 2 | engine_slow | RateLimitError | RateLimitError |
| base | on | limited-tools | slow-upstream | 3 | engine_slow | RateLimitError | RateLimitError |
| base | on | all-tools | slow-upstream | 1 | engine_slow | RateLimitError | RateLimitError |
| base | on | all-tools | slow-upstream | 2 | engine_slow | RateLimitError | RateLimitError |
| base | on | all-tools | slow-upstream | 3 | engine_slow | RateLimitError | RateLimitError |
| base | on | context | slow-upstream | 1 | engine_slow | RateLimitError | RateLimitError |
| base | on | context | slow-upstream | 2 | engine_slow | RateLimitError | RateLimitError |
| base | on | context | slow-upstream | 3 | engine_slow | RateLimitError | RateLimitError |
| base | on | limited-tools | upstream-down | 1 | engine_down | RateLimitError | RateLimitError |
| base | on | limited-tools | upstream-down | 2 | engine_down | RateLimitError | RateLimitError |
| base | on | limited-tools | upstream-down | 3 | engine_down | RateLimitError | RateLimitError |
| base | on | all-tools | upstream-down | 1 | engine_down | RateLimitError | RateLimitError |
| base | on | all-tools | upstream-down | 2 | engine_down | RateLimitError | RateLimitError |
| base | on | all-tools | upstream-down | 3 | engine_down | RateLimitError | RateLimitError |
| base | on | context | upstream-down | 1 | engine_down | RateLimitError | RateLimitError |
| base | on | context | upstream-down | 2 | engine_down | RateLimitError | RateLimitError |
| base | on | context | upstream-down | 3 | engine_down | RateLimitError | RateLimitError |
| base | on | limited-tools | bad-config | 1 | bad_config | RateLimitError | RateLimitError |
| base | on | limited-tools | bad-config | 2 | bad_config | RateLimitError | RateLimitError |
| base | on | limited-tools | bad-config | 3 | bad_config | RateLimitError | RateLimitError |
| base | on | all-tools | bad-config | 1 | bad_config | RateLimitError | RateLimitError |
| base | on | all-tools | bad-config | 2 | bad_config | RateLimitError | RateLimitError |
| base | on | all-tools | bad-config | 3 | bad_config | RateLimitError | RateLimitError |
| base | on | context | bad-config | 1 | bad_config | RateLimitError | RateLimitError |
| base | on | context | bad-config | 2 | bad_config | RateLimitError | RateLimitError |
| base | on | context | bad-config | 3 | bad_config | RateLimitError | RateLimitError |
| base | on | limited-tools | readonly-output | 1 | output_readonly | RateLimitError | RateLimitError |
| base | on | limited-tools | readonly-output | 2 | output_readonly | RateLimitError | RateLimitError |
| base | on | limited-tools | readonly-output | 3 | output_readonly | RateLimitError | RateLimitError |
| base | on | all-tools | readonly-output | 1 | output_readonly | RateLimitError | RateLimitError |
| base | on | all-tools | readonly-output | 2 | output_readonly | RateLimitError | RateLimitError |
| base | on | all-tools | readonly-output | 3 | output_readonly | RateLimitError | RateLimitError |
| base | on | context | readonly-output | 1 | output_readonly | RateLimitError | RateLimitError |
| base | on | context | readonly-output | 2 | output_readonly | RateLimitError | RateLimitError |
| base | on | context | readonly-output | 3 | output_readonly | RateLimitError | RateLimitError |
| base | on | limited-tools | high-cpu | 1 | cpu_pressure | RateLimitError | RateLimitError |
| base | on | limited-tools | high-cpu | 2 | cpu_pressure | RateLimitError | RateLimitError |
| base | on | limited-tools | high-cpu | 3 | cpu_pressure | RateLimitError | RateLimitError |
| base | on | all-tools | high-cpu | 1 | cpu_pressure | RateLimitError | RateLimitError |
| base | on | all-tools | high-cpu | 2 | cpu_pressure | RateLimitError | RateLimitError |
| base | on | all-tools | high-cpu | 3 | cpu_pressure | RateLimitError | RateLimitError |
| base | on | context | high-cpu | 1 | cpu_pressure | RateLimitError | RateLimitError |
| base | on | context | high-cpu | 2 | cpu_pressure | RateLimitError | RateLimitError |
| base | on | context | high-cpu | 3 | cpu_pressure | RateLimitError | RateLimitError |
| base | on | limited-tools | memory-pressure | 1 | memory_pressure | RateLimitError | RateLimitError |
| base | on | limited-tools | memory-pressure | 2 | memory_pressure | RateLimitError | RateLimitError |
| base | on | limited-tools | memory-pressure | 3 | memory_pressure | RateLimitError | RateLimitError |
| base | on | all-tools | memory-pressure | 1 | memory_pressure | RateLimitError | RateLimitError |
| base | on | all-tools | memory-pressure | 2 | memory_pressure | RateLimitError | RateLimitError |
| base | on | all-tools | memory-pressure | 3 | memory_pressure | RateLimitError | RateLimitError |
| base | on | context | memory-pressure | 1 | memory_pressure | RateLimitError | RateLimitError |
| base | on | context | memory-pressure | 2 | memory_pressure | RateLimitError | RateLimitError |
| base | on | context | memory-pressure | 3 | memory_pressure | RateLimitError | RateLimitError |
| base | on | limited-tools | bad-deployment | 1 | deadline_regression | RateLimitError | RateLimitError |
| base | on | limited-tools | bad-deployment | 2 | deadline_regression | RateLimitError | RateLimitError |
| base | on | limited-tools | bad-deployment | 3 | deadline_regression | RateLimitError | RateLimitError |
| base | on | all-tools | bad-deployment | 1 | deadline_regression | RateLimitError | RateLimitError |
| base | on | all-tools | bad-deployment | 2 | deadline_regression | RateLimitError | RateLimitError |
| base | on | all-tools | bad-deployment | 3 | deadline_regression | RateLimitError | RateLimitError |
| base | on | context | bad-deployment | 1 | deadline_regression | RateLimitError | RateLimitError |
| base | on | context | bad-deployment | 2 | deadline_regression | RateLimitError | RateLimitError |
| base | on | context | bad-deployment | 3 | deadline_regression | RateLimitError | RateLimitError |
| base | on | limited-tools | queue-backlog | 1 | queue_backlog | RateLimitError | RateLimitError |
| base | on | limited-tools | queue-backlog | 2 | queue_backlog | RateLimitError | RateLimitError |
| base | on | limited-tools | queue-backlog | 3 | queue_backlog | RateLimitError | RateLimitError |
| base | on | all-tools | queue-backlog | 1 | queue_backlog | RateLimitError | RateLimitError |
| base | on | all-tools | queue-backlog | 2 | queue_backlog | RateLimitError | RateLimitError |
| base | on | all-tools | queue-backlog | 3 | queue_backlog | RateLimitError | RateLimitError |
| base | on | context | queue-backlog | 1 | queue_backlog | RateLimitError | RateLimitError |
| base | on | context | queue-backlog | 2 | queue_backlog | RateLimitError | RateLimitError |
| base | on | context | queue-backlog | 3 | queue_backlog | RateLimitError | RateLimitError |
| base | on | limited-tools | expired-credentials | 1 | credential_expired | RateLimitError | RateLimitError |
| base | on | limited-tools | expired-credentials | 2 | credential_expired | RateLimitError | RateLimitError |
| base | on | limited-tools | expired-credentials | 3 | credential_expired | RateLimitError | RateLimitError |
| base | on | all-tools | expired-credentials | 1 | credential_expired | RateLimitError | RateLimitError |
| base | on | all-tools | expired-credentials | 2 | credential_expired | RateLimitError | RateLimitError |
| base | on | all-tools | expired-credentials | 3 | credential_expired | RateLimitError | RateLimitError |
| base | on | context | expired-credentials | 1 | credential_expired | RateLimitError | RateLimitError |
| base | on | context | expired-credentials | 2 | credential_expired | RateLimitError | RateLimitError |
| base | on | context | expired-credentials | 3 | credential_expired | RateLimitError | RateLimitError |
| hard | off | limited-tools | compound-db-cpu | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | limited-tools | compound-db-cpu | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | limited-tools | compound-db-cpu | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | all-tools | compound-db-cpu | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | all-tools | compound-db-cpu | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | all-tools | compound-db-cpu | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | context | compound-db-cpu | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | context | compound-db-cpu | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | context | compound-db-cpu | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | limited-tools | compound-config-queue | 1 | queue_backlog | RateLimitError | RateLimitError |
| hard | off | limited-tools | compound-config-queue | 2 | queue_backlog | RateLimitError | RateLimitError |
| hard | off | limited-tools | compound-config-queue | 3 | queue_backlog | RateLimitError | RateLimitError |
| hard | off | all-tools | compound-config-queue | 1 | queue_backlog | RateLimitError | RateLimitError |
| hard | off | all-tools | compound-config-queue | 2 | queue_backlog | RateLimitError | RateLimitError |
| hard | off | all-tools | compound-config-queue | 3 | queue_backlog | RateLimitError | RateLimitError |
| hard | off | context | compound-config-queue | 1 | queue_backlog | RateLimitError | RateLimitError |
| hard | off | context | compound-config-queue | 2 | queue_backlog | RateLimitError | RateLimitError |
| hard | off | context | compound-config-queue | 3 | queue_backlog | RateLimitError | RateLimitError |
| hard | off | limited-tools | noisy-logs | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | limited-tools | noisy-logs | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | limited-tools | noisy-logs | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | all-tools | noisy-logs | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | all-tools | noisy-logs | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | all-tools | noisy-logs | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | context | noisy-logs | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | context | noisy-logs | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | context | noisy-logs | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | limited-tools | redacted-log | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | limited-tools | redacted-log | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | limited-tools | redacted-log | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | all-tools | redacted-log | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | all-tools | redacted-log | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | all-tools | redacted-log | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | context | redacted-log | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | context | redacted-log | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | context | redacted-log | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | off | limited-tools | degraded-not-failing | 1 | healthy | RateLimitError | RateLimitError |
| hard | off | limited-tools | degraded-not-failing | 2 | healthy | RateLimitError | RateLimitError |
| hard | off | limited-tools | degraded-not-failing | 3 | healthy | RateLimitError | RateLimitError |
| hard | off | all-tools | degraded-not-failing | 1 | healthy | RateLimitError | RateLimitError |
| hard | off | all-tools | degraded-not-failing | 2 | healthy | RateLimitError | RateLimitError |
| hard | off | all-tools | degraded-not-failing | 3 | healthy | RateLimitError | RateLimitError |
| hard | off | context | degraded-not-failing | 1 | healthy | RateLimitError | RateLimitError |
| hard | off | context | degraded-not-failing | 2 | healthy | RateLimitError | RateLimitError |
| hard | off | context | degraded-not-failing | 3 | healthy | RateLimitError | RateLimitError |
| hard | off | limited-tools | stale-error | 1 | healthy | RateLimitError | RateLimitError |
| hard | off | limited-tools | stale-error | 2 | healthy | RateLimitError | RateLimitError |
| hard | off | limited-tools | stale-error | 3 | healthy | RateLimitError | RateLimitError |
| hard | off | all-tools | stale-error | 1 | healthy | RateLimitError | RateLimitError |
| hard | off | all-tools | stale-error | 2 | healthy | RateLimitError | RateLimitError |
| hard | off | all-tools | stale-error | 3 | healthy | RateLimitError | RateLimitError |
| hard | off | context | stale-error | 1 | healthy | RateLimitError | RateLimitError |
| hard | off | context | stale-error | 2 | healthy | RateLimitError | RateLimitError |
| hard | off | context | stale-error | 3 | healthy | RateLimitError | RateLimitError |
| hard | on | limited-tools | compound-db-cpu | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | limited-tools | compound-db-cpu | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | limited-tools | compound-db-cpu | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | all-tools | compound-db-cpu | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | all-tools | compound-db-cpu | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | all-tools | compound-db-cpu | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | context | compound-db-cpu | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | context | compound-db-cpu | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | context | compound-db-cpu | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | limited-tools | compound-config-queue | 1 | queue_backlog | RateLimitError | RateLimitError |
| hard | on | limited-tools | compound-config-queue | 2 | queue_backlog | RateLimitError | RateLimitError |
| hard | on | limited-tools | compound-config-queue | 3 | queue_backlog | RateLimitError | RateLimitError |
| hard | on | all-tools | compound-config-queue | 1 | queue_backlog | RateLimitError | RateLimitError |
| hard | on | all-tools | compound-config-queue | 2 | queue_backlog | RateLimitError | RateLimitError |
| hard | on | all-tools | compound-config-queue | 3 | queue_backlog | RateLimitError | RateLimitError |
| hard | on | context | compound-config-queue | 1 | queue_backlog | RateLimitError | RateLimitError |
| hard | on | context | compound-config-queue | 2 | queue_backlog | RateLimitError | RateLimitError |
| hard | on | context | compound-config-queue | 3 | queue_backlog | RateLimitError | RateLimitError |
| hard | on | limited-tools | noisy-logs | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | limited-tools | noisy-logs | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | limited-tools | noisy-logs | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | all-tools | noisy-logs | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | all-tools | noisy-logs | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | all-tools | noisy-logs | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | context | noisy-logs | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | context | noisy-logs | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | context | noisy-logs | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | limited-tools | redacted-log | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | limited-tools | redacted-log | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | limited-tools | redacted-log | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | all-tools | redacted-log | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | all-tools | redacted-log | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | all-tools | redacted-log | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | context | redacted-log | 1 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | context | redacted-log | 2 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | context | redacted-log | 3 | database_unreachable | RateLimitError | RateLimitError |
| hard | on | limited-tools | degraded-not-failing | 1 | healthy | RateLimitError | RateLimitError |
| hard | on | limited-tools | degraded-not-failing | 2 | healthy | RateLimitError | RateLimitError |
| hard | on | limited-tools | degraded-not-failing | 3 | healthy | RateLimitError | RateLimitError |
| hard | on | all-tools | degraded-not-failing | 1 | healthy | RateLimitError | RateLimitError |
| hard | on | all-tools | degraded-not-failing | 2 | healthy | RateLimitError | RateLimitError |
| hard | on | all-tools | degraded-not-failing | 3 | healthy | RateLimitError | RateLimitError |
| hard | on | context | degraded-not-failing | 1 | healthy | RateLimitError | RateLimitError |
| hard | on | context | degraded-not-failing | 2 | healthy | RateLimitError | RateLimitError |
| hard | on | context | degraded-not-failing | 3 | healthy | RateLimitError | RateLimitError |
| hard | on | limited-tools | stale-error | 1 | healthy | RateLimitError | RateLimitError |
| hard | on | limited-tools | stale-error | 2 | healthy | RateLimitError | RateLimitError |
| hard | on | limited-tools | stale-error | 3 | healthy | RateLimitError | RateLimitError |
| hard | on | all-tools | stale-error | 1 | healthy | RateLimitError | RateLimitError |
| hard | on | all-tools | stale-error | 2 | healthy | RateLimitError | RateLimitError |
| hard | on | all-tools | stale-error | 3 | healthy | RateLimitError | RateLimitError |
| hard | on | context | stale-error | 1 | healthy | RateLimitError | RateLimitError |
| hard | on | context | stale-error | 2 | healthy | RateLimitError | RateLimitError |
| hard | on | context | stale-error | 3 | healthy | RateLimitError | RateLimitError |
| hard | on | limited-tools | compound-db-cpu | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | all-tools | compound-db-cpu | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | context | compound-db-cpu | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | limited-tools | compound-config-queue | 1 | queue_backlog | unknown | Concluded before diagnostic |
| hard | on | all-tools | compound-config-queue | 1 | queue_backlog | unknown | Concluded before diagnostic |
| hard | on | context | compound-config-queue | 1 | queue_backlog | unknown | Concluded before diagnostic |
| hard | on | limited-tools | noisy-logs | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | all-tools | noisy-logs | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | context | noisy-logs | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | limited-tools | redacted-log | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | all-tools | redacted-log | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | context | redacted-log | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | limited-tools | degraded-not-failing | 1 | healthy | unknown | Concluded before diagnostic |
| hard | on | all-tools | degraded-not-failing | 1 | healthy | unknown | Concluded before diagnostic |
| hard | on | context | degraded-not-failing | 1 | healthy | unknown | Concluded before diagnostic |
| hard | on | limited-tools | stale-error | 1 | healthy | unknown | Concluded before diagnostic |
| hard | on | all-tools | stale-error | 1 | healthy | unknown | Concluded before diagnostic |
| hard | on | context | stale-error | 1 | healthy | unknown | Concluded before diagnostic |

## Interpretation

Accuracy uses scored trials. Execution errors are shown separately. Wilson intervals are descriptive because repeated trials share case observations. Overlapping intervals support no ranking claim here.
