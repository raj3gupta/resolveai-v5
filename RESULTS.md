# Live V2 and V3 comparison

On 27 November 2026, both versions completed all four controlled NST artwork scenarios after the three rate-limited V3 runs were retried. The saved report is at `eval-runs/resumed-comparison/summary.json`.

| Measure | V2 | V3 |
| --- | --- | --- |
| Completed investigations | 4/4 | 4/4 |
| Expected cause or correct abstention | 3/4 | 3/4 |
| Expected evidence signal appeared in the trace and answer | 4/4 | 4/4 |

Both versions distinguished connection refusal, a style request timeout, and an upstream HTTP 503. Both assigned `application_error` when the logs were unavailable, where the expected outcome was `unknown`. The V3 reviewer accepted the answer because the HTTP 500, successful liveness check, and failed log lookup were all reported accurately. Those facts establish the symptom and the evidence gap. They leave the cause unresolved.

The V3 review prompt was tightened after this comparison. It now explicitly requires evidence of a cause beyond the reported symptom. This is a change prompted by the development case above. Any rerun of that case measures the targeted behavior. Unseen cases are needed to measure broader improvement.

## Expanded 12-case run

The expanded live batch used the updated V3 verifier. Its saved report is at
`eval-runs/expanded-comparison/summary.json`.

| Measure | V2 | V3 |
| --- | --- | --- |
| Completed investigations | 10/12 | 11/12 |
| Expected cause or correct abstention across all attempts | 9/12 | 11/12 |
| Expected cause or correct abstention on the 10 cases both completed | 9/10 | 10/10 |

In the missing-evidence case, V3's trace shows the reviewer rejecting the first
answer for restating HTTP 500 without identifying a cause. The revised answer
returned `unknown`. V2 classified the same case as `application_error`.
This was the development case used to refine the reviewer prompt.

Both oversized-upload attempts stopped before Groq because the fixture checked
for `LIMIT_FILE_SIZE` and the Express logger recorded only the error message.
The fixture now includes the real middleware error code. V2 also failed output
validation on the offline case because the Groq reply omitted
`recommended_action`. These three attempts remain open for a resumed run.
