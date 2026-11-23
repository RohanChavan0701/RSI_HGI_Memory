# HGI: a memory for agent loops that learns between passes

HGI attaches to an agent loop and gives a frozen model a memory. No weights
change: everything the loop learns is typed, human-readable records in a store
under git.

Each pass has three steps:

1. **Forward pass.** The records that match the work are read from the store
   into the model's context, and the agent runs a task suite.
2. **Oracle.** Scorers grade what happened.
3. **Backward pass.** Every few passes, recurring failures are consolidated
   into new or revised records. The roles are separated: a consolidator
   drafts, an examiner attacks the draft, an adjudicator rules, and only the
   committer writes.

Every result is compared against the same run with the store detached.

![The dashboard on the demonstration store: memory attached against detached](docs/img/dashboard.png)

## Status

A research prototype. The loop runs end to end, offline on a deterministic
stub and on real models, and the test suite is green. What the runs show so
far is mostly a null result: **the memory the loop writes for itself has not
yet beaten the no-memory ablation on a real model.** Hand-written records
lifted a strong model on one pool and did nothing for a weak one. Every number
below is a single run with no repeats.

| Run | Actor | Memory attached | Detached | Reading |
|---|---|---|---|---|
| Demonstration, 6 tasks | deterministic stub | 0.50 → 1.00 | 0.50 flat | shows the mechanics only: the stub applies a record by keyword |
| Baseline, 6 tasks | gpt-oss-120b | 1.00 | 1.00 | suite saturated for this model |
| World, 52 tasks | gpt-oss-120b | 0.73 to 0.90 | not completed | moved within the run's own noise |
| Stream, 80 unseen tasks | gpt-oss-120b | 0.46 | 0.54 | no separation; no convention was learned |
| Stream, strict budget | gpt-oss-120b | 0.34 | 0.33 | one record won 7 rows on one lesson and lost 8 elsewhere |
| Economy, 80 unseen tasks | gpt-oss-120b | 0.47 | 0.53 | no record reached context on first sight |
| Text-to-SQL, 16 questions | gpt-oss-120b | 0.38 | 0.31 | one row apart; the admitted records were generic |
| Reasoning-core, 24 instances | Qwen3.6-35B | 0.79 | 0.88 | confounded: the shell lacked `nltk` |
| Incidents, 36 tasks | gpt-oss-120b | 0.47 (30 rows) | 0.47 | no record ever reached context (boot bug, since fixed) |
| Incidents, hand-written records | gpt-oss-120b | 0.69 | 0.47 before the records were reachable | the one lift, from records a human wrote; gpt-oss-20b did not convert (0.50 → 0.44) |

Each run's full write-up, including what went wrong, is in
[docs/results.md](docs/results.md).

Two later pilots on NVIDIA Nemotron sit beside their recorded traces:

- **Workflow drift** ([experiments/workflow-probe.md](experiments/workflow-probe.md)):
  a version-aware lesson completed 12/12 paired stateful tasks where a stale
  lesson completed 5/12. The lessons were hand-written.
- **Tool-output injection** ([experiments/security-evidence.md](experiments/security-evidence.md)):
  on two forged-authorization cases, one trust-boundary instruction cut
  unauthorized execution attempts from 2/2 to 0/2. The traces replay offline.

## Quickstart

Needs [uv](https://docs.astral.sh/uv/); it installs Python 3.14 itself. No
configuration or network is needed for the stub.

```bash
uv sync
```

```bash
uv run pytest
```

```bash
uv run hgi experiment run experiments/smoke.toml
```

```bash
uv run marimo run dashboard2.py
```

The smoke experiment runs the whole loop on the stub in a few seconds and
writes only under `runs/`, which git ignores. The dashboard opens on the
committed demonstration store.

To run on a real model, copy `.env.example` to `.env` and fill in an
OpenAI-compatible endpoint. Every `hgi` command reads `.env` first; a variable
left blank reads as unset, so no endpoint means the stub and no
`HGI_WEAVE_PROJECT` means an untraced run. The shipped experiment files use
W&B Inference and need `WANDB_ENTITY`.

On Windows PowerShell, set `$env:PYTHONUTF8 = "1"` first. The test suite is
green on Linux; native Windows still has failures, tracked in
[docs/carry-forward.md](docs/carry-forward.md).

## Commands

```
hgi boot        --pass n                 # assemble context, print the consultation plan
hgi evaluate    --session S-nnnn         # run the oracle
hgi close       --session S-nnnn         # file dispositions and observations
hgi consolidate                          # the backward pass
hgi lint                                 # check the store's invariants
hgi consult     --problem "<the work>"   # read the store from outside the loop
hgi experiment  run | show | report <file.toml>
```

`uv run hgi --help` lists the rest. Commands that write end in a git commit
naming the records they changed, so `./demo.sh`, which replays the
demonstration against `./store`, adds commits to this repository. Run it on a
scratch branch.

## Layout

| Path | What |
|---|---|
| `hgi/` | the loop: CLI, store, both passes, experiment runner; role prompts in `hgi/roles/` |
| `suite/` | the world: 20 task families, tools, scorers; the workflow and security pilots |
| `experiments/` | experiment files, hand-authored `seeds/`, committed `results/`, pilot traces |
| `store/` | the committed demonstration store |
| `tests/` | pytest |
| `dashboard2.py`, `agent_anatomy.py` | marimo notebooks: the dashboard, and what each role's prompt is built from |
| `docs/` | everything long-form, indexed in [docs/README.md](docs/README.md) |
