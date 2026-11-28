# HGI

A memory for agent loops. The model stays frozen. What the loop learns is
saved as plain-text records in a git-tracked store, and those records are
read back into the model's context on the next run.

Each pass does three things:

1. Read the matching records into context and run the task suite.
2. Score the results.
3. Every few passes, turn repeated failures into new or updated records.

Every experiment is also run with the memory switched off, for comparison.

![Dashboard: memory attached vs detached on the demo store](docs/img/dashboard.png)

## Results so far

This is a research prototype. The loop runs end to end and the tests pass.
On real models, the memory the loop writes for itself has not yet beaten the
no-memory run. Records written by hand did help a strong model on one task
pool (0.47 to 0.69). All numbers are single runs.

Full write-ups: [docs/results.md](docs/results.md).

## Run it

You need [uv](https://docs.astral.sh/uv/). No API key or network is needed.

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

To use a real model, copy `.env.example` to `.env` and fill in the endpoint.

## More

- [AGENTS.md](AGENTS.md): how the loop works, commands, layout, conventions.
- [docs/](docs/README.md): the spec, results, decision log and research notes.

## Credits

The original hackathon codebase (September 2026) was built with Slava Zinevich.
