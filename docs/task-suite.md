# The world: the task suite

The suite the loop is judged on is composed from task families under one
fault profile, and pinned by a hash over every task's presentation, its
world (the files and routes it runs in) and the profile (spec § 14.1). A
family is hand-written or transcribed once from a public dataset into
`suite/data/`, so a run needs no network:

| Family | Tasks | Source | What it grades |
|---|---|---|---|
| `genesis` | 6 | hand-written | the § 14 demonstration: HTTP faults, a shell budget, a file report, a schema |
| `conventions` | 10 | hand-written | facts of this world a model meets on first contact: files with no trailing newline (`wc -l` undercounts), a paging API, an API moved under `/v2`, quoted CSV commas, a byte order mark — each proven to fail naively and pass when known |
| `mbpp` | 257 | [google-research-datasets/mbpp](https://huggingface.co/datasets/google-research-datasets/mbpp), sanitized test split, CC-BY-4.0 | write `solution.py`, run `tests.py` under three shell calls; the dataset's own asserts are the hidden check |
| `tables` | 100 | [TableBench](https://huggingface.co/datasets/Multilingual-Multimodal-NLP/TableBench), Apache-2.0, the scalar-answer rows | one question over `table.csv`, graded by a normalizer with tolerance |
| `api` | 100 | the same TableBench rows, odd positions | the same questions through a paged JSON API under a budget of pages plus two |
| `transfer` | 6 | hand-written | the `conventions` conventions re-dressed — the same no-trailing-newline files, paging API and `/v2` move worn as different file names, a different API surface and different endpoints — so a record whose hook reads the convention scores here and one that memorised a path or a filename does not |
| `curriculum` | 84 | generated (`suite/families/curriculum.py`) | seven lessons of the world in twelve clothes each — the five `conventions` lessons, an export that ends with a `TOTAL` row, a route under `/secure` that answers 401 until the token in `token.txt` is passed — each clothing a different instance from a seeded generator, disjoint from the hand-written families' names and routes, budgeted with one call to spare for discovering the convention; the pool a stream experiment deals from |
| `curriculum-strict` | 84 | generated, the same clothes | the same tasks budgeted at exactly the knowing policy's calls, so the convention costs a call the budget does not hold: only a pass that already knows it — from the store, or from the model — stays within budget |
| `text2sql` | 18 | [birdsql/bird_mini_dev](https://huggingface.co/datasets/birdsql/bird_mini_dev), `financial` subset, CC-BY-SA-4.0, over the pinned `financial.sqlite`, every table kept whole | one BIRD question over a SQLite database shipped into the working directory; the agent inspects the schema with the shell tool and returns a `SELECT`, graded by re-executing it and comparing its rows to the gold query's rows (a set/row comparison, never a string one — the gold SQL is the grading key, re-executed, never shown); the transferable convention is the schema's own SQLite-dialect quirks (text dates via `STRFTIME`, a ratio needing `CAST` or it integer-divides to a wrong-but-running answer, coded statuses, a reserved-word `order`) |
| `text2sql-strict` | 18 | the same questions and database | budgeted at exactly the knowing floor of one shell call, so discovering the schema convention costs a call the budget does not hold: only a pass that already knows it — from the store, or from the model — stays within budget |
| `text2sql-holdout` | 14 | the same database, a disjoint group of questions | held-out questions whose templates are disjoint from `text2sql`'s while their schema conventions are shared, so a record admitted on the graded group is measured for transfer rather than re-learned |
| `incidents` | 36 | `hearth/tenant-incident` scenarios, hand-authored, worn four ways | nine incident bundles in four clothes each — one brief per bundle, the operator's readings served at `/readings/<name>` under a budget of the cause readings plus one: the class must be named and a cause reading cited, and citing the bundle's decoy reading — the loud one a naive read reaches for — fails the task however right the class is; dressing 0 is the bundle as authored and dressings 1–3 rename every reading and service, shift the host ports by a thousand each and the clock by three hours each, pairwise disjoint, so a record that learned *the loud reading is the decoy* scores on the next clothing and one that memorised `pool-debug` or `orders` scores on none; each bundle's lesson is the shape of its decoy (`decoy-dependency`, `decoy-saturation`, `decoy-state`) and its `knowing` floor the count of its cause readings |
| `incidents-strict` | 36 | the same four clothes of the same nine bundles | the same tasks budgeted at exactly the cause readings, so the one wrong turn costs a call the budget does not hold: only a pass that already knows which readings carry the cause — from the store, or from the model — stays within budget |
| `reasoning-core` | 24 | [sileod/reasoning-core](https://github.com/sileod/reasoning-core), MIT, v0.5.0, pinned instances | produce-and-verify: twelve regex-following and twelve cfg-generation instances, graded by the generator's own checker (`regex.fullmatch`; NLTK Earley membership) on the answer alone, budgeted at the one verification call plus one to spare |
| `reasoning-core-strict` | 24 | the same instances | budgeted at exactly the one verification call, so a wrong first candidate cannot be repaired within budget |
| `reasoning-core-hard` | 24 | the same generators at the harder tier | regex level 5, grammar level 3, ten-to-sixteen-token grammar members, on seeds disjoint from the moderate tier; one call to spare |
| `reasoning-core-hard-strict` | 24 | the harder tier's instances | the same instances at exactly the one verification call |
| `workflow-experience`, `workflow-selection`, `workflow-test` | 12 each | synthetic (`suite/families/workflow_drift.py`) | a shell-free conditional action-selection probe (`execute`, `clarify` or `confirm` from the request's arguments and confirmation state), the three splits on disjoint operation names and prompt templates; no scripted policy, so the stub establishes nothing on them (see `experiments/workflow-probe.md`) |

## Lessons

A task that turns on a convention names it as its **lesson**
(`suite/lessons.py`), and every lesson is tiered by how its failure shows
in the trace: *loud* (the tool error names the convention — the 410 naming
`/v2`, the 401 naming the token file, the parse error on the byte order
mark), *visible* (the failure is silent but the convention is in the tool
output the pass read — a `next` field on the page it stopped at, a quoted
comma or a footer row in the file it counted), *invisible* (nothing in the
trace shows it — a file with no trailing newline reads the same as one
with). Every task in a lesson family carries its naive first-contact policy
as its scripted policy, so the **naive outcome** — the answer or the error
a policy that does not know the lesson produces — is derived by running it
against a fault-free world. A failed row whose result equals the naive
outcome, or whose error (or any tool error in its trace) is of the naive
error's class, is a **naive-shape** failure: the lesson missed the way first
contact misses it, decided by the task's own construction and no judge. The `incidents` lessons are tiered *visible* and keyed on the shape of the bundle's decoy readings, the one thing the four clothes of a bundle share.

## Quality

Correctness saturates where a model passes a lesson at first contact, and
the memory's value is then the cost, not the pass: a pass that knows a
convention spends the knowing policy's calls, and its method carries; one
that discovers it spends the discovery, and its method may fit the
instance. Every curriculum task declares the knowing policy's calls
(`Task.knowing`) and carries a **metamorphic twin** (`Task.twin`) — the
same names, columns and routes over different data, from a second seed,
with its own gold — and every row records its shell commands and model
turns. Three scorers grade a solution's quality beside its correctness,
each a success rate in `[0, 1]` like the rest:

| Series | Grades | Evaluable on |
|---|---|---|
| `solution_economy` | the knowing policy's calls over the calls the pass spent on budgeted tools; zero on a failed row | a task with a knowing floor |
| `turn_economy` | the same over model turns, the floor being one turn per knowing call and one to answer | a task with a knowing floor and a row that records turns |
| `method_transfer` | the pass's last shell command replayed in the twin world: its last line of output names the twin's gold, or not | a passed row of a task with a twin whose pass issued a shell command |

A method that transfers reads the convention; one that fits the instance —
or a pass that read the file and computed in its head, leaving no
replayable command — does not.

The fault profile says how many leading HTTP calls of a faulted task fail,
whether HTTP calls are budgeted, and whether shell output truncates. An
experiment file carries the suite as `[suite]` (families, a seeded sample
size, the profile), deep-merged per arm; a hand-run names a TOML with the
same table in `$HGI_SUITE`. `hgi suite show` prints the resolved suite and
its hash. The deterministic stub runs only the families that carry scripted
policies (`genesis`, and `conventions` and `transfer` naively); every other
family fails on it honestly.
