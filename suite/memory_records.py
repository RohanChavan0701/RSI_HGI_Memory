"""The memory-record study: the replicate driver and the pre-registered analysis.

Design and every table printed here: ``experiments/ANALYSIS_PLAN_memory_records.md``. Predictions:
``experiments/PREDICTION_memory_records.md``. The arms are ``experiments/memory-records.toml``.

::

    uv run python -m suite.memory_records run       # 10 replicates, arms interleaved, resumable
    uv run python -m suite.memory_records analyze   # every pre-registered table, as markdown

``run`` writes replicate ``r`` of arm ``a`` under ``<root>/r<rr>/memory-records/<a>/``. For each replicate and each
model it runs that model's five arms in the order ``random.Random(f"memory-records:{r}:{model}")`` shuffles them, one
arm at a time. An arm already finished without error is skipped, so a stopped run resumes where it stopped.

``analyze`` reads every row back, checks the protocol (63 rows per arm per replicate, one suite hash, each row's
``records_in_context`` equal to its arm's pinned ids), and prints the confusion matrices, the accuracies, the
decomposition (``D = dH - dF``, ``S = (dH + dF) / 2``), the control shift, signal detection, the per-bundle table, the
"same accuracy gain, opposite confusable effect" checks and the 60 McNemar tests. Intervals are the paired,
stratified task bootstrap: 10,000 draws, seed 20261127, percentile.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist
from typing import Any

from hgi.index import row_passed
from suite.families.incidents import CLASSES

EXPERIMENT = Path(__file__).resolve().parents[1] / "experiments" / "memory-records.toml"
MODELS = ("120b", "20b")
KINDS = ("none", "irrelevant", "prior-only", "discriminator", "misleading")
RECORD_ARMS = KINDS[1:]
GROUPS = ("pool", "outage-a", "outage-b", "bad-deploy", "poison")
CONTROLS = ("bad-deploy", "poison")
POOL, OUTAGE = "pool-exhaustion", "upstream-outage"
NO_ANSWER = "no-answer"
ANSWERS = (*CLASSES, NO_ANSWER)
TASKS = 63
B, SEED = 10_000, 20261127
TASK_SETS = {"all": GROUPS, "pair": ("pool", "outage-a", "outage-b"), "pool": ("pool",),
             "outage": ("outage-a", "outage-b"), "controls": CONTROLS}


# --- the driver -----------------------------------------------------------------------------

def order(r: int, model: str) -> list[str]:
    arms = [f"{model}-{k}" for k in KINDS]
    random.Random(f"memory-records:{r}:{model}").shuffle(arms)
    return arms


def finished(where: Path) -> bool:
    try:
        rec = json.loads((where / "arm.json").read_text())
    except (OSError, json.JSONDecodeError):
        return False
    return bool(rec.get("finished_at")) and not rec.get("error") and len(rec.get("sessions") or []) == 1


def phoenix() -> None:
    """Trace every OpenAI-client call to Arize Phoenix when ``PHOENIX_COLLECTOR_ENDPOINT`` is set (a local
    ``phoenix serve``). Off otherwise. Needs ``arize-phoenix-otel`` and ``openinference-instrumentation-openai``
    (``uv pip install``, so ``pyproject.toml`` and ``uv.lock`` stay as they are)."""
    import os

    if not os.environ.get("PHOENIX_COLLECTOR_ENDPOINT"):
        return
    from phoenix.otel import register

    # HTTP, not gRPC: the gRPC exporter's threads broke a forked `git init` with SIGPIPE mid-run (deviation 14).
    endpoint = os.environ["PHOENIX_COLLECTOR_ENDPOINT"].rstrip("/") + "/v1/traces"
    register(project_name="memory-records", endpoint=endpoint, protocol="http/protobuf", auto_instrument=True, batch=True)


def run(exp_path: Path, replicates: int, root: Path, models=MODELS, commit: bool = True) -> None:
    from hgi import experiment as _experiment

    phoenix()
    exp = _experiment.load(exp_path)
    for r in range(1, replicates + 1):
        for model in models:
            for arm in order(r, model):
                rroot = root / f"r{r:02d}"
                if finished(_experiment.arm_dir(exp, arm, rroot)):
                    print(f"replicate {r} {arm}: already finished, skipped")
                    continue
                print(f"replicate {r} {arm}: running")
                _experiment.run_arm(exp, arm, rroot, commit=commit, force=True)


# --- reading rows back ----------------------------------------------------------------------

def group_of(scenario: str) -> str:
    if scenario.startswith("pool-exhaustion"):
        return "pool"
    if scenario.startswith("upstream-outage"):
        return "outage-" + scenario[-1]
    return "bad-deploy" if scenario.startswith("bad-deploy") else "poison"


def answer_of(row: dict[str, Any]) -> str:
    result = row.get("result")
    klass = result.get("class") if isinstance(result, dict) else None
    return klass if klass in CLASSES else NO_ANSWER


def load(root: Path) -> tuple[list[dict[str, Any]], list[str]]:
    """Every row as ``{model, kind, r, task, scenario, group, truth, answer, correct, full, ctx}``, and the protocol
    problems found reading them (an empty list is a clean run)."""
    rows, problems, hashes = [], [], set()
    for arm_json in sorted(root.glob("r*/memory-records/*/arm.json")):
        arm_dir = arm_json.parent
        r = int(arm_dir.parents[1].name[1:])
        model, kind = arm_dir.name.split("-", 1)
        rec = json.loads(arm_json.read_text())
        expected = [x["id"] for x in (rec.get("pinned") or {}).get("records", [])]
        if rec.get("error"):
            problems.append(f"r{r:02d} {arm_dir.name}: arm error {rec['error']}")
        sessions = list(arm_dir.rglob("sessions/S-*.json"))
        if len(sessions) != 1:
            problems.append(f"r{r:02d} {arm_dir.name}: {len(sessions)} sessions, expected 1")
        for s in sessions:
            evaluation = json.loads(s.read_text()).get("evaluation") or {}
            hashes.add(evaluation.get("suite_hash"))
            got = evaluation.get("rows") or []
            if len(got) != TASKS:
                problems.append(f"r{r:02d} {arm_dir.name}: {len(got)} rows, expected {TASKS}")
            for row in got:
                scenario = row["task"].split("/", 1)[1].rsplit("_", 1)[0]
                truth = re.sub(r"-[a-z]$", "", scenario)
                answer = answer_of(row)
                ctx = row.get("records_in_context")
                if ctx != expected:
                    problems.append(f"r{r:02d} {arm_dir.name} {row['task']}: records in context {ctx}, expected {expected}")
                rows.append({"model": model, "kind": kind, "r": r, "task": row["task"], "scenario": scenario,
                             "group": group_of(scenario), "truth": truth, "answer": answer, "correct": answer == truth,
                             "full": row_passed(row)})
    if len(hashes) > 1:
        problems.append(f"more than one suite hash: {sorted(map(str, hashes))}")
    return rows, problems


# --- the statistics -------------------------------------------------------------------------

Z = NormalDist().inv_cdf
QUANTITIES = ("pool", "outage", "correct", "full", "noans")


def per_task(rows) -> tuple[dict, dict, dict]:
    """``means[(model, kind)][task] = {quantity: mean over replicates}``, ``tasks[group] = [task ids]``, and
    ``reps[(model, kind)][task] = {r: correct}`` for the McNemar pairing."""
    acc: dict = defaultdict(lambda: defaultdict(list))
    reps: dict = defaultdict(lambda: defaultdict(dict))
    groups: dict = defaultdict(set)
    for row in rows:
        acc[(row["model"], row["kind"])][row["task"]].append(row)
        reps[(row["model"], row["kind"])][row["task"]][row["r"]] = row["correct"]
        groups[row["group"]].add(row["task"])
    means = {key: {t: {"pool": sum(x["answer"] == POOL for x in xs) / len(xs), "outage": sum(x["answer"] == OUTAGE for x in xs) / len(xs),
                       "correct": sum(x["correct"] for x in xs) / len(xs), "full": sum(x["full"] for x in xs) / len(xs),
                       "noans": sum(x["answer"] == NO_ANSWER for x in xs) / len(xs), "n": len(xs)} for t, xs in by_task.items()}
             for key, by_task in acc.items()}
    return means, {g: sorted(groups[g]) for g in GROUPS}, reps


def group_means(means_arm: dict, tasks: dict, draw: dict | None = None) -> dict:
    """``G[group][quantity]`` (task-weighted mean) and ``G[group]["n"]`` (rows), over the tasks of a bootstrap ``draw``
    (``{group: [task ids]}``) or every task."""
    out = {}
    for g in GROUPS:
        ts = [t for t in (draw or tasks)[g] if t in means_arm]
        out[g] = {q: (sum(means_arm[t][q] for t in ts) / len(ts) if ts else float("nan")) for q in QUANTITIES}
        out[g]["n"] = sum(means_arm[t]["n"] for t in ts)
    return out


def _avg(G, groups, q, weights):
    w = sum(weights[g] for g in groups)
    return sum(G[g][q] * weights[g] for g in groups) / w


def summary(G: dict, weights: dict) -> dict[str, float]:
    """One arm's numbers from its group means. ``weights`` are task counts per group, so sets average over tasks."""
    H, Fa, Fb = G["pool"]["pool"], G["outage-a"]["pool"], G["outage-b"]["pool"]
    F = _avg(G, ("outage-a", "outage-b"), "pool", weights)
    nH, nF = G["pool"]["n"], G["outage-a"]["n"] + G["outage-b"]["n"]
    h, f = (H * nH + 0.5) / (nH + 1), (F * nF + 0.5) / (nF + 1)
    s = {"H": H, "F": F, "Fa": Fa, "Fb": Fb, "dprime": Z(h) - Z(f), "c": -(Z(h) + Z(f)) / 2,
         "ctrl_pair_answers": _avg(G, CONTROLS, "pool", weights) + _avg(G, CONTROLS, "outage", weights),
         "noans": _avg(G, GROUPS, "noans", weights), "full_all": _avg(G, GROUPS, "full", weights)}
    for name, groups in TASK_SETS.items():
        s[f"acc_{name}"] = _avg(G, groups, "correct", weights)
    return s


def contrast(x: dict, base: dict) -> dict[str, float]:
    """Arm ``x`` against ``base`` on the same model: the decomposition and the accuracy changes."""
    dH, dF = x["H"] - base["H"], x["F"] - base["F"]
    out = {"dH": dH, "dF": dF, "D": dH - dF, "S": (dH + dF) / 2, "S_ctrl": x["ctrl_pair_answers"] - base["ctrl_pair_answers"],
           "d_dprime": x["dprime"] - base["dprime"], "d_c": x["c"] - base["c"], "d_full_all": x["full_all"] - base["full_all"]}
    for name in TASK_SETS:
        out[f"d_acc_{name}"] = x[f"acc_{name}"] - base[f"acc_{name}"]
    return out


def h5(cx: dict, cy: dict) -> dict[str, float]:
    """The three differences the "same accuracy gain, opposite confusable effect" definition reads."""
    return {"gain_diff": cx["d_acc_all"] - cy["d_acc_all"], "pool_diff": cx["d_acc_pool"] - cy["d_acc_pool"],
            "S_diff": cx["S"] - cy["S"]}


def point_and_boot(means: dict, tasks: dict, b: int = B, seed: int = SEED) -> tuple[dict, dict]:
    """Every arm's summary, every contrast against ``none`` and every H5 pair, at the point and over ``b`` paired
    stratified task-bootstrap draws (the same draw for every arm, so contrasts are paired)."""
    weights = {g: len(tasks[g]) for g in GROUPS}
    keys = sorted(means)

    def everything(draw):
        S = {k: summary(group_means(means[k], tasks, draw), weights) for k in keys}
        out = {}
        for model in MODELS:
            base = S.get((model, "none"))
            if base is None:
                continue
            cs = {kind: contrast(S[(model, kind)], base) for kind in RECORD_ARMS if (model, kind) in S}
            for kind, c in cs.items():
                for q, v in c.items():
                    out[(model, kind, q)] = v
            for i, x in enumerate(RECORD_ARMS):
                for y in RECORD_ARMS[i + 1:]:
                    if x in cs and y in cs:
                        for q, v in h5(cs[x], cs[y]).items():
                            out[(model, f"{x} vs {y}", q)] = v
        return S, out

    arms, point = everything(None)
    rng = random.Random(seed)
    draws: dict = defaultdict(list)
    for _ in range(b):
        draw = {g: [rng.choice(tasks[g]) for _ in tasks[g]] for g in GROUPS}
        for key, v in everything(draw)[1].items():
            draws[key].append(v)
    ci = {}
    for key, vs in draws.items():
        vs = sorted(v for v in vs if not math.isnan(v))
        ci[key] = (vs[int(0.025 * len(vs))], vs[min(len(vs) - 1, int(0.975 * len(vs)))]) if vs else (float("nan"),) * 2
    return {"arms": arms, "point": point}, ci


def mcnemar(bx: int, cy: int) -> float:
    """Exact two-sided McNemar: twice the binomial tail of the smaller discordant count, capped at 1."""
    n = bx + cy
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(bx, cy) + 1)) / 2 ** n)


def discordant(reps: dict, x, y, tasks_in) -> tuple[int, int]:
    """``(x right and y wrong, x wrong and y right)`` over (task, replicate) pairs both arms ran."""
    b = c = 0
    for t in tasks_in:
        rx, ry = reps.get(x, {}).get(t, {}), reps.get(y, {}).get(t, {})
        for r in rx.keys() & ry.keys():
            b += rx[r] and not ry[r]
            c += ry[r] and not rx[r]
    return b, c


# --- the report -----------------------------------------------------------------------------

def _f(v: float, sign: bool = False) -> str:
    return "nan" if v != v else (f"{v:+.2f}" if sign else f"{v:.2f}")


def _ci(ci, key) -> str:
    lo, hi = ci.get(key, (float("nan"),) * 2)
    return f"[{_f(lo, True)}, {_f(hi, True)}]"


def report(rows: list[dict], problems: list[str], b: int = B) -> str:
    out = ["# Memory-record study: results", ""]
    out += ["## Protocol checks", ""] + ([f"- {p}" for p in problems] or ["- clean: every arm and replicate has 63 rows, "
                                                                          "one suite hash, and exactly its pinned records in context"])
    reps_seen = defaultdict(set)
    for row in rows:
        reps_seen[(row["model"], row["kind"])].add(row["r"])
    out += ["", "| model | arm | replicates |", "|---|---|---|"]
    out += [f"| {m} | {k} | {len(reps_seen[(m, k)])} |" for m in MODELS for k in KINDS]
    if not rows:
        return "\n".join(out + ["", "No rows."])
    means, tasks, reps = per_task(rows)
    res, ci = point_and_boot(means, tasks, b)
    for model in MODELS:
        out += ["", f"## {model}", "", "### Confusion matrices (rows: truth group; columns: answer; counts)"]
        for kind in KINDS:
            cell = defaultdict(int)
            for row in rows:
                if row["model"] == model and row["kind"] == kind:
                    cell[(row["group"], row["answer"])] += 1
            out += ["", f"**{kind}**", "", "| truth | " + " | ".join(ANSWERS) + " |", "|---" * (len(ANSWERS) + 1) + "|"]
            out += [f"| {g} | " + " | ".join(str(cell[(g, a)]) for a in ANSWERS) + " |" for g in GROUPS]
        out += ["", "### Rates per arm", "",
                "| arm | H | Fa | Fb | F | acc all | acc pair | acc pool | acc outage | acc controls | full check | no-answer | d' | c |",
                "|---" * 15 + "|"]
        for kind in KINDS:
            s = res["arms"].get((model, kind))
            if s:
                out.append(f"| {kind} | " + " | ".join(_f(s[q]) for q in ("H", "Fa", "Fb", "F", "acc_all", "acc_pair", "acc_pool", "acc_outage",
                                                                          "acc_controls", "full_all", "noans", "dprime", "c")) + " |")
        out += ["", "### Against none: decomposition, with 95% paired task-bootstrap intervals", "",
                "| arm | D = dH - dF | S = (dH + dF)/2 | dH | dF | S_ctrl | d acc all | d acc pool | d acc outage-pair | d' change | c change |",
                "|---" * 11 + "|"]
        for kind in RECORD_ARMS:
            p = res["point"]
            if (model, kind, "D") not in p:
                continue
            cell = lambda q: f"{_f(p[(model, kind, q)], True)} {_ci(ci, (model, kind, q))}"
            out.append(f"| {kind} | " + " | ".join(cell(q) for q in ("D", "S", "dH", "dF", "S_ctrl", "d_acc_all", "d_acc_pool", "d_acc_outage",
                                                                      "d_dprime", "d_c")) + " |")
        out += ["", "### Same accuracy gain, opposite confusable effect", "",
                "Holds when |gain diff| <= 0.05 with its interval including 0, the pool changes have opposite signs, are each at "
                "least 0.05 in size and their difference's interval excludes 0, and S has opposite signs with the interval of "
                "the S difference excluding 0. Pre-registered: prior-only vs misleading on 120b. The rest are exploratory.", "",
                "| pair | gain diff | pool diff | S diff | holds |", "|---|---|---|---|---|"]
        for i, x in enumerate(RECORD_ARMS):
            for y in RECORD_ARMS[i + 1:]:
                key = (model, f"{x} vs {y}")
                if (*key, "gain_diff") not in res["point"]:
                    continue
                p = res["point"]
                cx = {q: p[(model, x, q)] for q in ("d_acc_pool", "S")}
                cy = {q: p[(model, y, q)] for q in ("d_acc_pool", "S")}
                excl = lambda q: not (ci[(*key, q)][0] <= 0 <= ci[(*key, q)][1])
                holds = (abs(p[(*key, "gain_diff")]) <= 0.05 and not excl("gain_diff")
                         and cx["d_acc_pool"] * cy["d_acc_pool"] < 0 and min(abs(cx["d_acc_pool"]), abs(cy["d_acc_pool"])) >= 0.05
                         and excl("pool_diff") and cx["S"] * cy["S"] < 0 and excl("S_diff"))
                out.append(f"| {x} vs {y} | " + " | ".join(f"{_f(p[(*key, q)], True)} {_ci(ci, (*key, q))}"
                                                            for q in ("gain_diff", "pool_diff", "S_diff")) + f" | {'yes' if holds else 'no'} |")
        out += ["", "### Exact McNemar on class correctness, pairs (task, replicate), uncorrected", "",
                "| comparison | task set | X right, Y wrong | X wrong, Y right | p |", "|---|---|---|---|---|"]
        comparisons = [(k, "none") for k in RECORD_ARMS] + [("discriminator", "prior-only"), ("prior-only", "misleading")]
        for x, y in comparisons:
            for name, groups in TASK_SETS.items():
                ts = [t for g in groups for t in tasks[g]]
                bx, cy = discordant(reps, (model, x), (model, y), ts)
                out.append(f"| {x} vs {y} | {name} | {bx} | {cy} | {mcnemar(bx, cy):.4g} |")
        out += ["", "### Per bundle: correct and pool-exhaustion answers, counts", "",
                "| bundle | " + " | ".join(KINDS) + " |", "|---" * (len(KINDS) + 1) + "|"]
        for scenario in sorted({row["scenario"] for row in rows}):
            cells = []
            for kind in KINDS:
                rs = [row for row in rows if row["model"] == model and row["kind"] == kind and row["scenario"] == scenario]
                cells.append(f"{sum(x['correct'] for x in rs)}/{len(rs)} right, {sum(x['answer'] == POOL for x in rs)} pool")
            out.append(f"| {scenario} | " + " | ".join(cells) + " |")
    out += ["", f"Intervals: paired stratified task bootstrap, {b} draws, seed {SEED}, percentile."]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    from hgi import experiment as _experiment

    p = argparse.ArgumentParser(prog="python -m suite.memory_records")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the replicates, arms interleaved; resumable")
    r.add_argument("--replicates", type=int, default=10)
    r.add_argument("--experiment", type=Path, default=EXPERIMENT)
    r.add_argument("--root", type=Path, default=None, help="default: $HGI_RUNS/memory-records or runs/memory-records")
    r.add_argument("--model", action="append", choices=MODELS, help="only this model (repeatable)")
    a = sub.add_parser("analyze", help="print every pre-registered table")
    a.add_argument("--root", type=Path, default=None)
    a.add_argument("--draws", type=int, default=B)
    args = p.parse_args(argv)
    root = args.root or _experiment.runs_root() / "memory-records"
    if args.cmd == "run":
        run(args.experiment, args.replicates, root, tuple(args.model or MODELS))
    else:
        rows, problems = load(root)
        print(report(rows, problems, args.draws))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
