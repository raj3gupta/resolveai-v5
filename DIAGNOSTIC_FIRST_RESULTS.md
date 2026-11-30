# ResolveAI evaluation

| Suite | Gate | Profile | Model | Correct / scored | Accuracy | 95% Wilson | Errors | Mean tokens | P95 tokens | Mean calls | Follow-up attempted / scored | Mean latency (ms) |
|---|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| hard | on | context | openai/gpt-oss-120b | 0/6 | 0.0% | 0.0%–39.0% | 0 | 1650.3 | 1697 | 1.0 | 0/6 | 11127.8 |
| hard | on | context-diagnostic-first | openai/gpt-oss-120b | 5/6 | 83.3% | 43.6%–97.0% | 0 | 3356.2 | 4723 | 3.2 | 6/6 | 17208.6 |

## Per-case agreement

| Suite | Gate | Profile | Model | Case | Most common result | Agreement |
|---|---|---|---|---|---|---|
| hard | on | context | openai/gpt-oss-120b | compound-config-queue | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | compound-db-cpu | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | degraded-not-failing | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | noisy-logs | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | redacted-log | unknown | 1/1 |
| hard | on | context | openai/gpt-oss-120b | stale-error | unknown | 1/1 |
| hard | on | context-diagnostic-first | openai/gpt-oss-120b | compound-config-queue | queue_backlog | 1/1 |
| hard | on | context-diagnostic-first | openai/gpt-oss-120b | compound-db-cpu | database_unreachable | 1/1 |
| hard | on | context-diagnostic-first | openai/gpt-oss-120b | degraded-not-failing | healthy | 1/1 |
| hard | on | context-diagnostic-first | openai/gpt-oss-120b | noisy-logs | database_unreachable | 1/1 |
| hard | on | context-diagnostic-first | openai/gpt-oss-120b | redacted-log | unknown | 1/1 |
| hard | on | context-diagnostic-first | openai/gpt-oss-120b | stale-error | healthy | 1/1 |

## Paired case outcomes

A case is correct when a strict majority of its trials is correct. Pairing uses scored cases with equal trial counts.

| Suite | Model | A | B | Paired scored cases | A only correct | B only correct | Wilson intervals |
|---|---|---|---|---:|---:|---:|---|
| hard | openai/gpt-oss-120b | context (on) | context-diagnostic-first (on) | 6 | 0 | 5 | Disjoint |

## Failed attempts

| Suite | Gate | Profile | Case | Trial | Expected | Reported | Observation |
|---|---|---|---|---:|---|---|---|
| hard | on | context | compound-db-cpu | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | context | compound-config-queue | 1 | queue_backlog | unknown | Concluded before diagnostic |
| hard | on | context | noisy-logs | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | context | redacted-log | 1 | database_unreachable | unknown | Concluded before diagnostic |
| hard | on | context-diagnostic-first | redacted-log | 1 | database_unreachable | unknown | Probe did not confirm proposal |
| hard | on | context | degraded-not-failing | 1 | healthy | unknown | Concluded before diagnostic |
| hard | on | context | stale-error | 1 | healthy | unknown | Concluded before diagnostic |

## Interpretation

Accuracy uses scored trials. Execution errors are shown separately. Wilson intervals are descriptive because repeated trials share case observations. Overlapping intervals support no ranking claim here.
