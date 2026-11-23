# Experiments

How an experiment is declared and run, the shipped experiment files, and the stream design.
What each run found is in [results.md](results.md); the task families are in
[task-suite.md](task-suite.md). Paths are relative to the repository root.

An experiment file fixes every per-run decision outside the run: the models
it may use, which role runs on which, how many rounds and how many passes a
round holds (the consolidation cadence, written into the arm's bars),
whether the memory is attached or detached, any bar overridden, which suite
it runs on, and how many tasks the oracle evaluates at once. `hgi experiment run` gives each arm a
fresh store under `runs/<experiment>/<arm>/`, in a git repository of its own,
seeds it priced for the arm's pass model, and drives the same commands
`demo.sh` drives through the command surface; `arm.json` beside the store
records what the arm resolved to and its curve. The format is documented in
`hgi/experiment.py`.

```
hgi experiment show   experiments/baseline.toml     # every arm's resolved plan; nothing touched
hgi experiment run    experiments/baseline.toml     # every arm, or --arm <name> (repeatable); --force reruns
hgi experiment report experiments/baseline.toml     # the curves, read back from the arm stores
hgi experiment models                                # the ids the endpoint serves (W&B Inference by default)
```

| File | Arms | Question |
|---|---|---|
| `experiments/smoke.toml` | stub, attached and detached, 1 round × 2 | does the runner close the loop; the tests run it |
| `experiments/baseline.toml` | `openai/gpt-oss-120b`, attached and detached, 3 × 2 | the § 14 run on a real frozen model |
| `experiments/model-sweep.toml` | `gpt-oss-20b`, `gpt-oss-120b`, `Qwen3.6-35B-A3B`, each attached and detached, plus the roles split: the small model acts, the large one consolidates, examines and adjudicates | behaviour under a model swap (§ 14.4); whether separation of powers lets a weak actor learn from a strong judge |
| `experiments/cadence.toml` | `gpt-oss-120b` attached, consolidating every 1, 2 and 3 passes over six | how often to consolidate |
| `experiments/probe.toml` | `gpt-oss-120b` attached, 2 × 2, the hand-written families | every role request on a real model end to end; the reply log is the evidence |
| `experiments/world.toml` | `gpt-oss-120b` and `gpt-oss-20b` attached, `gpt-oss-120b` detached, the split roles; 52 tasks from five families, first two HTTP calls faulted | a world with conventions the model cannot already know: does the attached curve separate |
| `experiments/transfer.toml` | `gpt-oss-120b` attached and detached, `gpt-oss-20b` attached; `genesis`, `conventions`, `api` and `transfer`, first two HTTP calls faulted | a convention held twice in different clothes: does a record admitted on one family score on the same convention re-dressed as another |
| `experiments/stream.toml` | `gpt-oss-120b` attached and detached, `gpt-oss-20b` attached, on the `curriculum` pool; `gpt-oss-120b` attached and detached on `curriculum-strict`; ten batches of eight, consolidation every two, batches 1 and 2 revisited | the stream: first-sight performance on unseen tasks as the store grows, paired per batch and per lesson, with the same-shape recurrence per lesson; on the strict pool, whether the memory saves the discovery call |
| `experiments/economy.toml` | `gpt-oss-120b` attached and detached on the `curriculum` pool, ten batches of eight, a different deal | the stream graded on quality: economy of calls and turns, and method transfer to the twin world, where correctness saturates |
| `experiments/incidents.toml` | three actors on the `incidents` pool, each attached against its own detached ablation — `gpt-oss-120b`, `Llama-3.3-70B-Instruct` as the same-class peer, and `gpt-oss-20b` at `reasoning_effort = "low"` as the weak actor — plus the weak actor with `DeepSeek-V4-Pro` on the whole backward pass; the 36 tasks as a stream, twelve batches of three, consolidation every two, batches 1 and 2 revisited, faults off | first-sight diagnosis of unseen bundles balanced over the three decoy shapes, the four clothes of a scenario dealt into the same pool so a re-dressed bundle arrives after its source; `solution_economy` here is the step count — the cause readings over the calls the walk spent; the sweep pairs each actor against itself, and the seventh arm asks what a strong judge teaches a weak actor |
| `experiments/stream-probe.toml` | `gpt-oss-120b` attached and detached, two batches of five | a stream arm end to end on the endpoint |
| `experiments/stream-smoke.toml` | stub, attached and detached, four batches of four | the stream runner end to end offline; the tests run it |
| `experiments/incidents-smoke.toml` | stub, attached and detached on `incidents`, attached on `incidents-strict`, twelve batches of three | the incidents stream end to end offline over the three decoy shapes, the naive walk dying on the budget on both pools; the tests run it |
| `experiments/reasoning-core.toml` | `Qwen3.6-35B-A3B` attached and detached, `gpt-oss-20b` attached, the backward pass on `DeepSeek-V4-Pro`, on the `reasoning-core` pool; the Qwen actor attached and detached on `reasoning-core-strict`; 24 tasks as six batches of four, consolidation every two, batches 1 and 2 revisited | first-sight produce-and-verify on unseen regexes and grammars: whether a method — verify with the checker before answering — transfers as a record; on the strict pool, whether it saves the repair call |
| `experiments/text2sql.toml` | `gpt-oss-120b` attached and detached, `gpt-oss-20b` attached, the backward pass on `DeepSeek-V4-Pro`, on the `text2sql` and `text2sql-holdout` pools; `gpt-oss-120b` attached and detached on `text2sql-strict`; 16 questions as eight batches of two, consolidation every two, batches 1 and 2 revisited | first-sight text-to-SQL over one schema: whether the database's own conventions (TEXT dates, integer division, coded literals, a reserved column name) transfer as records to unseen questions; on the strict pool, whether the store saves the schema-discovery call |

**Seeded arms.** Each of `stream`, `transfer`, `world`, `incidents`,
`reasoning-core` and `text2sql` also carries `*-seeded` arms: the same arm
started from a hand-authored mature store under `experiments/seeds/<world>/`
(`seed = "<world>"` on the arm, injected before pass 1 by `hgi/seeds.py`)
instead of the empty genesis store. Seeded against attached against detached
on the same batches reads what the injected decisions buy, what learning them
costs, and — on the strict pools — whether an injected record saves the call
the budget does not hold; `experiments/seeds/README.md` is the design and
`experiments/seeds/AUTHORING.md` the rule a seed follows.

The shipped files run on W&B Inference (`https://api.inference.wandb.ai/v1`):
the key is `$WANDB_API_KEY` or the netrc entry `wandb login` wrote, and the
endpoint refuses a request with no `entity/project` to attribute usage to, so
`WANDB_ENTITY` must be set and the experiment names its Weave project. A
CoreWeave endpoint is a model entry with its own `base_url` and
`api_key_env`. Arms of one experiment trace into one Weave project, each call
carrying `hgi.experiment` and `hgi.arm`, each evaluation named by its arm.
The dashboard's store picker lists every arm; choosing one shows its
projections, its escalation queue and every arm of its experiment on one
chart, refreshing while the arm runs. Every chart is an altair chart
(hover a mark for the row behind it): the score curve over every arm with
the chosen arm at full ink and a rule where it admitted a record; the
solution-quality and cost-of-a-pass series as small multiples, one panel a
measure; a stream arm's lessons as a lesson × pass heatmap and a per-lesson
bar per arm; the competence projection as one stacked bar a record. The
Compute tab reads the trace store on request: every model call carries its
tokens and latency in Weave with `hgi.arm`, `hgi.pass` and `hgi.role` as
attributes, so one filtered query charts tokens and seconds per pass by
role and by the model that served the call, the backward pass charged to
the pass it followed. A retrofitted arm (`runs/retrofit/<name>`, made by
`hgi experiment retrofit`) is listed like any arm — a directory no
experiment file declares is read as an experiment from its `arm.json`
files — and its Retrofit tab charts the snapshots the retrofit writes after
every pass as they land: the observation pile by shape, one panel a state,
and the store's counts pass by pass; a button reads the original store
beside it from the source arm's history and names where the two part.

## The stream

A suite experiment runs the same tasks every pass, so its curve measures
whether the store learned *those* tasks. A **stream** experiment
(`suite/stream.py`, the `[stream]` table of an arm) deals a pool into
batches balanced over lessons and meets a new batch every pass: pass *k*
boots with what the store holds, evaluates batch *k* **at first sight** —
nothing in the store was learned on those tasks — closes on it, and
consolidates at each round's end. Every batch is a validation set once and
a training set afterwards, and the curve is first-sight performance on
unseen tasks as the store grows: the shape a knowledge base is asked to
improve, where the work that arrives is always new and the conventions
recur. A detached arm draws the same batches with no store, so the
comparison is paired per batch and per lesson; `revisit` names batches the
attached arm meets again after the stream, which measures retention on
seen tasks against transfer to unseen ones.

The **evolution log** (`hgi/evolution.py`) is derived from the arm's store
after the run and written beside it as `evolution.json` and `evolution.md`,
with the experiment's paired report at `runs/<experiment>/evolution.md`
(`hgi experiment evolution`): per pass, each row's symptom (`pass`,
`naive`, `wrong`, `error:<class>`), the records in context and which
lessons their text mentions (a keyword heuristic, logged as one), the
observations filed and what the consolidation after the pass admitted,
declined, retired or dismissed; per lesson, the first-sight series as a
grid of symbols, and the naive-shape failures before and after the first
pass that had a record mentioning the lesson in context — the same-shape
recurrence the memory exists to stop; and beside every pass rate the
quality means, `economy / turns / transfer` (economy derived from the
row's call counts and the task's floor, so it reads on runs scored before
the series existed). Every count is a floor from one run.
