"""The memory-record study's plumbing, offline: a pinned arm puts exactly its record into every row's context."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from hgi import experiment as _experiment

EXPERIMENTS = Path(__file__).resolve().parents[1] / "experiments"


def _stub_copy(tmp_path: Path) -> _experiment.Experiment:
    """experiments/memory-records.toml with both models swapped for the stub, its pinned files beside it."""
    src = (EXPERIMENTS / "memory-records.toml").read_text()
    for alias in ("gpt-oss-120b-t1", "gpt-oss-20b-low-t1"):
        src = src.replace(f"[models.{alias}]", f"[models.{alias}]\nstub = true")
    (tmp_path / "memory-records").mkdir()
    for f in (EXPERIMENTS / "memory-records").glob("*.json"):
        (tmp_path / "memory-records" / f.name).write_text(f.read_text())
    toml = tmp_path / "memory-records.toml"
    toml.write_text(src)
    return _experiment.load(toml)


def test_the_pinned_files_carry_the_pre_registered_texts():
    plan = (EXPERIMENTS / "ANALYSIS_PLAN_memory_records.md").read_text()
    flat = " ".join(line[2:] if line.startswith("> ") else line for line in plan.splitlines())
    assert json.loads((EXPERIMENTS / "memory-records" / "none.json").read_text()) == []
    for arm in ("irrelevant", "prior-only", "discriminator", "misleading"):
        (record,) = json.loads((EXPERIMENTS / "memory-records" / f"{arm}.json").read_text())
        assert record["id"] == "D-0001" and record["decision"] in flat, f"{arm}: the record is not the plan's text"
        assert 65 <= len(record["decision"].split()) <= 75


@pytest.mark.parametrize("arm,ids", [("120b-none", []), ("120b-discriminator", ["D-0001"])])
def test_a_pinned_arm_puts_its_record_on_every_row(tmp_path, monkeypatch, arm, ids):
    monkeypatch.delenv("HGI_WEAVE_PROJECT", raising=False)
    exp = _stub_copy(tmp_path)
    record = _experiment.run_arm(exp, arm, tmp_path / "runs", commit=False)
    assert [r["id"] for r in record["pinned"]["records"]] == ids
    (session,) = (tmp_path / "runs" / "memory-records" / arm).rglob("sessions/S-*.json")
    rows = json.loads(session.read_text())["evaluation"]["rows"]
    assert len(rows) == 63 and all(r["records_in_context"] == ids for r in rows)


def test_pinned_records_refuse_an_attached_arm():
    with pytest.raises(ValueError):
        _experiment.ArmSpec(mode="attached", pinned="x.json")


def _rows(kind: str, outage_answer: str, reps: int = 2) -> list[dict]:
    """Synthetic rows over a miniature pool: pool tasks answer pool-exhaustion, outage tasks answer ``outage_answer``,
    controls answer their truth."""
    from suite.memory_records import group_of

    scenarios = ["pool-exhaustion-a", "pool-exhaustion-b", "upstream-outage-a", "upstream-outage-b", "bad-deploy-a", "poison-message-a"]
    out = []
    for s in scenarios:
        truth = s[:-2]
        for i in range(2):
            for r in range(1, reps + 1):
                answer = "pool-exhaustion" if truth == "pool-exhaustion" else outage_answer if truth == "upstream-outage" else truth
                out.append({"model": "120b", "kind": kind, "r": r, "task": f"incidents-wide/{s}_{i}", "scenario": s,
                            "group": group_of(s), "truth": truth, "answer": answer, "correct": answer == truth, "full": False})
    return out


def test_the_decomposition_and_the_paired_test_on_known_rows():
    from suite import memory_records as m

    rows = _rows("none", "pool-exhaustion") + _rows("discriminator", "upstream-outage")
    means, tasks, reps = m.per_task(rows)
    res, ci = m.point_and_boot(means, tasks, b=200)
    p = res["point"]
    assert (p[("120b", "discriminator", "dH")], p[("120b", "discriminator", "dF")]) == (0.0, -1.0)
    assert (p[("120b", "discriminator", "D")], p[("120b", "discriminator", "S")]) == (1.0, -0.5)
    assert p[("120b", "discriminator", "d_acc_outage")] == 1.0 and p[("120b", "discriminator", "S_ctrl")] == 0.0
    assert ci[("120b", "discriminator", "D")] == (1.0, 1.0), "every task moves the same way, so every draw agrees"
    assert m.discordant(reps, ("120b", "discriminator"), ("120b", "none"), tasks["outage-a"] + tasks["outage-b"]) == (8, 0)
    assert m.mcnemar(6, 0) == 0.03125 and m.mcnemar(0, 0) == 1.0 and m.mcnemar(10, 2) == pytest.approx(0.0386, abs=1e-4)
    assert "| discriminator |" in m.report(rows, [], b=50)


def test_the_driver_interleaves_resumes_and_the_analysis_reads_it_back(tmp_path, monkeypatch):
    from suite import memory_records as m

    monkeypatch.delenv("HGI_WEAVE_PROJECT", raising=False)
    exp = _stub_copy(tmp_path)
    assert sorted(m.order(1, "120b")) == sorted(f"120b-{k}" for k in m.KINDS) and m.order(1, "120b") != m.order(2, "120b")
    m.run(exp.path, 1, tmp_path / "runs", models=("120b",), commit=False)
    m.run(exp.path, 1, tmp_path / "runs", models=("120b",), commit=False)  # a second call finds every arm finished
    rows, problems = m.load(tmp_path / "runs")
    assert problems == [] and len(rows) == 5 * 63
    assert {r["kind"] for r in rows} == set(m.KINDS) and all(r["answer"] == m.NO_ANSWER for r in rows), "the stub dies on the budget"
    assert "clean" in m.report(rows, problems, b=20)


def test_a_bare_string_error_is_classified_not_a_crash():
    from suite.lessons import error_class

    assert error_class("model call failed: timeout") == "endpoint" and error_class("something odd") == "other"
    assert error_class({"message": "HTTP 410 Gone", "cause": None}) == "http-410" and error_class(None) == "none"
