# Stamp: an engineering-review harness for Physical-Engineering's Last Exam

Lead developer: Khozhijon. I led the project from idea to submission and directed an AI pair-programmer (Claude Code) that helped write the code, which I reviewed and tested.

Stamp is the Google [`custom-openai`](https://github.com/google-research/ple/tree/main/sample_submissions/custom-openai) reference harness (Apache-2.0), with the checks a licensed engineer makes before stamping a package. Each check can be switched off, so its effect can be measured.

| Layer | Switch | What it does |
|---|---|---|
| Project anchor | `STAMP_ANCHOR` | The evaluator runs commands in a parent folder (`/filesystem`) while the task says "You are working in `/filesystem/<project>`". Stamp checks that folder exists and starts every bash call there and resolves relative paths against it, so `output/...` lands where the grader reads it. |
| Engineering rules | `STAMP_PROMPT` | Adds practice rules to the system prompt: hard constraints first, read the source documents, scripted calculations with units, cite clauses, exact output format. |
| Contract | `STAMP_CONTRACT` | Before work, one call turns the task text into a checklist (deliverables, hard constraints, requirements, inputs) pinned in the conversation. Paths the task text does not name are dropped. If the model returns no JSON twice, the output paths the task text names are used. |
| Gate | `STAMP_GATE` | When the agent says it is done, a script in the task container checks that every deliverable exists, is not empty and opens in its format (zip, xlsx, docx, json, py, pdf, ifc, csv; other files, such as md, are only checked for existing and not being empty). Problems go back to the agent (up to 2 rounds). |
| Persistence audit | `STAMP_PERSIST` | If the agent says "done" with more than half its time left, it must audit every checklist item with evidence (a command output or a file line) and fix what fails, up to 2 rounds. Weak models otherwise stop after minutes of a 6-hour budget. |
| Cold review | `STAMP_REVIEW` | A fresh conversation with bash and file reading (told not to write) and no memory of the work re-derives the key numbers and checks each requirement. High and medium defects go back to the agent for one more pass. It runs only if at least 20 minutes are left, and uses at most a quarter of the time left (45 min cap). |

Nothing reads task names, graders or reference files; every check works from the task text and the files the agent wrote.

## Measured so far

Free models, one run per task and arm, so read these as indications.

| Comparison | Mean score |
|---|---|
| Stamp vs the bare reference harness, 3 paired tasks, Gemini 3 Flash | 0.132 vs 0.049 (2.9x the cost) |
| Stamp vs the bare reference harness, 6 paired tasks, 3.5-flash-lite | 0.096 vs 0.069 (1.6x the cost) |
| Stamp on 3.5-flash-lite vs 3.1-flash-lite, 15 paired tasks | 0.095 vs 0.027 |

The Gemini 3 Flash gain is all delivery: in two of the three pairs the bare harness wrote its package outside the project folder. Per-run figures are in [`docs/gemini-3-flash-runs.csv`](docs/gemini-3-flash-runs.csv), and one package is in [`docs/example-gemini-3-flash-cooling-water/`](docs/example-gemini-3-flash-cooling-water/).

Known limits of this commit, found in the run logs and kept here because `artifacts/` were made by this code:

- The gate can ask for files that belong inside `submission.zip` as loose files beside it. 63 of its 64 missing-file findings over 32 Flash-Lite runs were of this kind.
- The cold review runs on the same model as the agent and is not an independent check.
- The gate checks that files open, not that the numbers in them agree.

## Files

| File | Purpose |
|---|---|
| `serve.py` | The reference agent loop (tools, MCP, streaming, compaction, deadlines), plus the Stamp hooks and the reviewer's side loop. |
| `stamp.py` | Contract, gate and cold review. |
| `taskbridge.py` | Google's serve-protocol implementation, unchanged. |
| `artifacts/` | Outputs of the dev-set runs behind the numbers (17 of 29 tasks). |
| `docs/` | Figures, per-run figures for Gemini 3 Flash, one example package. |
| `submission.yaml` | Entry declaration (`model_api`). |
| `tests/mock_run.py` | Offline end-to-end test of the Stamp control flow, with a scripted model and a local folder (no Docker, no key). |

## Model

`submission.yaml` declares `google-cloud/gemini-4-neon`, the top model on the public PLE leaderboard. For local dev runs, the same code runs on any OpenAI-compatible endpoint (`gemini/<model>` with a free Google AI Studio key, or `openai-compatible/<model>`). `artifacts/` were generated with `gemini/gemini-3.5-flash-lite` as both agent and judge; rubric scores from that judge should not be trusted.

## Test

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python tests/mock_run.py
```

All switches default to on; each is turned off with `0` (`STAMP_ANCHOR`, `STAMP_PROMPT`, `STAMP_CONTRACT`, `STAMP_GATE`, `STAMP_PERSIST`, `STAMP_REVIEW`). Setting all six to `0` gives the bare reference harness. `tests/mock_run.py` needs no Docker and no key; it prints one `PASS` or `FAIL` line per check and exits 0 when all pass.

To run dev tasks, clone [google-research/ple](https://github.com/google-research/ple) and point its `eval/run.py` at this folder, as its README describes.
