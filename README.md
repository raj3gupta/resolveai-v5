# ResolveAI V5

ResolveAI investigates failures in a neural style transfer artwork service. It reads diagnostics, reports its evidence, and can apply a supported recovery action in the local evaluation after approval.

| Version | Workflow |
| --- | --- |
| V1 | Groq chooses read-only diagnostics through the existing LangGraph workflow. |
| V2 | Same diagnosis workflow, with a batch runner that stages labeled failures and reports results. |
| V3 | Adds an evidence review node. Groq checks the proposed diagnosis against numbered observations. The graph can ask for one revision within the original four-tool-round budget. If review still fails or is unavailable, the graph returns an unresolved result. |
| V4 | Adds request-level engine metrics and configuration history for deeper diagnosis. |
| V5 | Offers three recovery tools: restore a previous timeout, retry a request once, or resume a paused local engine and retry. It verifies recovery by checking the generated image. |

The evidence review uses the same model as diagnosis. Source IDs are validated in code. The reviewer can still make mistakes, so use saved traces to check any apparent improvement.

## Setup

Install Python 3.10 or newer and Node.js, then run these commands from the project folder.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
npm --prefix nst install
python -m unittest discover -s tests -v
```

Copy `.env.example` to `.env` and set your own `GROQ_API_KEY` to run an evaluation that calls the model. The simulated artwork evaluation uses the real Express route with a test upstream service and opens no MongoDB connection.

The live V5 recovery evaluation requires a separately installed Python NST engine that provides `nst_engine.NSTEngine`. Pass its directory and Python interpreter with `--engine-dir` and `--engine-python` to `python evaluation/live_engine_case.py --recover --output <new-output-directory>`. Use `--help` for details.

## Compare versions

```sh
python evaluation/evaluate.py --output eval-runs/first-comparison
```

Every case receives a generic artwork failure alert with the observed HTTP status. Many different causes share HTTP 500, and two authentication cases share HTTP 401. A fresh suite attempts all 20 cases across seven failure families for both V2 and V3. The label is stored with the saved trace for scoring. It is excluded from the model messages. To run fewer cases, add one or more `--case` options. Use `--help` to see all case names. To rerun after a rate limit, supply the previous batch with `--resume-from` and use a new output directory. The runner copies completed matching traces and repeats failed or missing cases.

```sh
python evaluation/evaluate.py \
  --resume-from eval-runs/first-comparison \
  --output eval-runs/resumed-comparison
```

The agent retries brief Groq rate limits twice. Longer limits are recorded as execution failures so they remain visible in the completion count.

Open `summary.json` in the chosen directory. It counts completed investigations, category matches, cause matches, and matches between cited evidence signals and the trace. It also reports the number of cause matches per failure family. Failed attempts stay in the denominator. Cause and evidence matching use case-specific text patterns, so review any borderline match against the trace. The report includes each recommendation beside its rubric for human scoring. These are controlled scenarios for comparing behavior, with broader accuracy still to be measured.

For a normal investigation against an already running service, use `python agent.py alert.json --version v3`. Set `RESOLVEAI_BASE_URL` for the service supplying the diagnostics.

## Expanded case list

| Area | Cases |
| --- | --- |
| Transport | Connection refused, connection closed before a reply, style request timeout |
| Upstream responses | 404 route missing, 422 input rejected, 429 rate-limited, 500 internal error, 502 bad gateway, 503 unavailable, 504 gateway timeout |
| Authentication | Missing cookie, expired test cookie reported as invalid or expired |
| Request parsing | Missing multipart boundary, malformed JSON |
| Upload | Missing style image, unexpected file field, unsupported type, over the actual 10 MiB limit |
| Output | Image write fails because the parent path is a file |
| Evidence | Failure logs are unavailable, so the expected answer is unknown |

The upstream HTTP responses come from a test fixture. The upload failures use the actual NST upload middleware, and the output failure exercises a real filesystem error in a temporary copy of the NST backend. The evaluator verifies the injected fault before giving the agent the alert.

To extend the previous comparison and reuse its completed traces:

```sh
python evaluation/evaluate.py \
  --resume-from eval-runs/expanded-comparison \
  --output eval-runs/twenty-case-comparison
```

The 20 cases include related variations and reused development cases. Report results by family as well as overall. They do not establish accuracy on an independently held-out suite.
