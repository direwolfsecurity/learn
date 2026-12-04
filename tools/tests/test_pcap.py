"""Tests for the PCAP exercise checker. The exercises here are made up for
the tests and live only in temporary folders."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from packs import check_all  # noqa: E402
from pcap import load_scenarios, sample  # noqa: E402


def write(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def pack() -> dict:
    return {"schema": 1, "id": "test-arp", "type": "pcap", "title": "Test ARP", "summary": "Only for the tests.",
            "version": "1.0.0", "level": "intro", "minutes": 5, "frameworks": ["cte:902"],
            "released": "2026-12-04", "publisher": "Test School",
            "changes": [{"version": "1.0.0", "date": "2026-12-04", "notes": "First release."}]}


def exercise() -> dict:
    return {
        "scenario": "arp",
        "options": {"noise_pairs": {"min": 1, "max": 3}, "unanswered": True},
        "intro": "Open it in Wireshark.",
        "questions": [
            {"id": "who-answered", "ask": "Which MAC address answered the request for {target_ip}?",
             "answer": "target_mac", "hint": "Opcode 2.", "explain": "Frame {reply_frame}: {target_mac}.",
             "points": 2},
            {"id": "lonely", "ask": "Which address got no answer?", "answer": "unanswered_ip",
             "explain": "{unanswered_ip} was asked {unanswered_tries} times."},
        ],
    }


def check(tmp_path: Path, doc: dict) -> list[str]:
    folder = tmp_path / "packs" / "pcap" / "test-arp"
    write(folder / "pack.json", pack())
    write(folder / "exercise.json", doc)
    _, errors = check_all(tmp_path)
    return errors


def test_scenario_list_is_there():
    scenarios = load_scenarios()
    assert "arp" in scenarios
    assert any(f["name"] == "target_mac" for f in scenarios["arp"]["facts"])


def test_good_exercise(tmp_path):
    assert check(tmp_path, exercise()) == []
    catalog, _ = check_all(tmp_path)
    assert catalog["packs"][0]["type"] == "pcap" and catalog["packs"][0]["items"] == 2


def with_question(**change) -> dict:
    doc = exercise()
    doc["questions"][0] = {**doc["questions"][0], **change}
    return doc


@pytest.mark.parametrize("doc, message", [
    ({**exercise(), "scenario": "dns"}, "is not one ForgeRange has"),
    ({**exercise(), "options": {"noise_pairs": 99}}, "noise_pairs must be a whole number"),
    ({**exercise(), "options": {"noise_pairs": {"min": 4, "max": 1}}}, "min is bigger than max"),
    ({**exercise(), "options": {"loud": True}}, "has no option"),
    ({**exercise(), "options": {"spoof": "yes"}}, "is not valid under any of the given schemas"),
    ({**exercise(), "options": {"spoof": 1}}, "must be true or false"),
    (with_question(answer="mac_of_target"), "is not a fact of arp"),
    (with_question(answer="attacker_mac"), "needs \"spoof\": true"),
    (with_question(ask="Which MAC is {target_mac}?"), "which is the answer"),
    (with_question(hint="It is {target_mac}."), "which is the answer"),
    (with_question(ask="Who has {nothing}?"), "{nothing}, which is not a fact"),
    (with_question(ask="Who has { this?"), "not a {fact_name}"),
    (with_question(explain="<b>bold</b>"), "HTML tag"),
    (with_question(points=9), "9 is greater than the maximum"),
    ({**exercise(), "questions": []}, "should be non-empty"),
])
def test_bad_exercises(tmp_path, doc, message):
    errors = check(tmp_path, doc)
    assert any(message in e for e in errors), errors


def test_question_ids_are_unique(tmp_path):
    doc = exercise()
    doc["questions"][1]["id"] = "who-answered"
    assert any("used twice" in e for e in check(tmp_path, doc))


def test_sample_fills_in_examples():
    text = sample(exercise())
    assert "Which MAC address answered the request for 192.168.1.40?" in text
    assert "answer (example): b8:27:eb:5d:02:e1" in text
