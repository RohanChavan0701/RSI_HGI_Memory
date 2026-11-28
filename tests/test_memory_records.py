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
    src = src.replace('weave_project = "hgi-experiments"\n', "")  # offline: trace nowhere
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
