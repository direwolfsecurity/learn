"""Tests for the network map checker (packs of type netmap). The maps
here are made from the repo's own packs and live in temporary folders."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from netmap import facts, sample  # noqa: E402
from packs import ROOT, check_all  # noqa: E402

READ = json.loads((ROOT / "packs" / "netmap" / "netmap-team-network" / "map.json").read_text(encoding="utf-8"))
BUILD = json.loads((ROOT / "packs" / "netmap" / "netmap-build-dmz" / "map.json").read_text(encoding="utf-8"))


def write(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def pack() -> dict:
    return {"schema": 1, "id": "test-map", "type": "netmap", "title": "Test map", "summary": "Only for the tests.",
            "version": "1.0.0", "level": "intro", "minutes": 5, "frameworks": ["cte:504"],
            "released": "2026-12-04", "publisher": "Test School",
            "changes": [{"version": "1.0.0", "date": "2026-12-04", "notes": "First release."}]}


def check(tmp_path: Path, doc: dict) -> list[str]:
    folder = tmp_path / "packs" / "netmap" / "test-map"
    write(folder / "pack.json", pack())
    write(folder / "map.json", doc)
    _, errors = check_all(tmp_path)
    return errors


def test_good_maps(tmp_path):
    assert check(tmp_path, READ) == []
    assert check(tmp_path, BUILD) == []


def test_schema_catches_shape(tmp_path):
    doc = copy.deepcopy(READ)
    doc["parts"] = []
    errors = check(tmp_path, doc)
    assert errors and "map.json" in errors[0]


@pytest.mark.parametrize("change, message", [
    (lambda d: d["questions"][0].update(answer="you.nothing"), "answer must name a fact"),
    (lambda d: d["questions"][0].update(ask="Is {you.gateway} right?"), "which is the answer"),
    (lambda d: d["networks"][2].update(cidr="192.168.{team}.0/30"), "no free address"),
    (lambda d: d["devices"][1].update(at=[1, 1]), "shares its cell"),
])
def test_engine_checks(tmp_path, change, message):
    doc = copy.deepcopy(READ)
    change(doc)
    errors = check(tmp_path, doc)
    assert any(message in e for e in errors), errors


def test_build_solution_must_work(tmp_path):
    doc = copy.deepcopy(BUILD)
    doc["solution"]["links"].append(["switch-a", "switch-b"])
    errors = check(tmp_path, doc)
    assert any("does not meet it" in e for e in errors), errors


def test_sample_and_facts():
    one = sample(READ, 3)
    assert "answer:" in one and "(you)" in one
    assert sample(READ, 3) == one and sample(READ, 4) != one
    listed = facts(READ)
    assert "{you.gateway}" in listed and "{inside-net.broadcast}" in listed
    assert "[ok]" in sample(BUILD) and "[--]" not in sample(BUILD)
