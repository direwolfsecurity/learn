"""Tests for the packet builder checker. The packs here are made up for the
tests and live only in temporary folders."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from packets import kit_reference, load_reference, sample  # noqa: E402
from packs import check_all  # noqa: E402

REPO = Path(__file__).resolve().parents[2]


def write(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def pack() -> dict:
    return {"schema": 1, "id": "test-syn", "type": "packets", "title": "Test SYN", "summary": "Only for the tests.",
            "version": "1.0.0", "level": "intro", "minutes": 5, "frameworks": ["cte:501"],
            "released": "2026-12-04", "publisher": "Test School",
            "changes": [{"version": "1.0.0", "date": "2026-12-04", "notes": "First release."}]}


def builder() -> dict:
    tcp = ["eth", "ip", "tcp"]
    return {
        "hosts": {"pc": {"os": "windows"}, "web": {"os": "linux"}},
        "values": {"eph": {"number": [49152, 65535]}, "cseq": {"number": [1000, 4000000000]}},
        "puzzles": [{
            "id": "syn-ack", "title": "Answer the SYN", "ask": "{pc.name} sends a SYN. Build the reply.",
            "explain": "Ack = {cseq+1}.",
            "given": [{"from": "pc", "to": "web", "layers": tcp,
                       "fields": {"tcp.sport": "{eph}", "tcp.dport": "80", "tcp.seq": "{cseq}", "tcp.ack": "0",
                                  "tcp.flags": "SYN"}}],
            "reply": {"from": "web", "to": "pc", "layers": tcp, "any": ["tcp.seq"],
                      "fields": {"tcp.sport": "80", "tcp.dport": "{eph}", "tcp.seq": "1", "tcp.ack": "{cseq+1}",
                                 "tcp.flags": "SYN, ACK"}},
        }],
    }


def check(tmp_path: Path, doc: dict) -> list[str]:
    folder = tmp_path / "packs" / "packets" / "test-syn"
    write(folder / "pack.json", pack())
    write(folder / "builder.json", doc)
    _, errors = check_all(tmp_path)
    return errors


def test_good_pack(tmp_path):
    assert check(tmp_path, builder()) == []
    catalog, _ = check_all(tmp_path)
    assert catalog["packs"][0]["type"] == "packets" and catalog["packs"][0]["items"] == 1


def changed(fn) -> dict:
    doc = copy.deepcopy(builder())
    fn(doc)
    return doc


@pytest.mark.parametrize("doc, message", [
    (changed(lambda d: d["puzzles"][0]["reply"].update(layers=["eth", "tcp"])), "layers must be one of"),
    (changed(lambda d: d["puzzles"][0]["reply"].update(layers=["eth", "ipx"])), "is not one of"),
    (changed(lambda d: d["puzzles"][0].update(ask="Hi {who}")), "{who} is not one of the values"),
    (changed(lambda d: d["puzzles"][0]["reply"]["fields"].update({"tcp.flags": "SYN, WAT"})), "not a TCP flag"),
    (changed(lambda d: d["puzzles"][0]["given"][0]["fields"].pop("tcp.sport")), "tcp.sport has no value"),
    (changed(lambda d: d["puzzles"][0].update(explain="<b>x</b>")), "HTML tag"),
    (changed(lambda d: d["hosts"]["pc"].update(os="dos")), "is not one of"),
    (changed(lambda d: d.update(puzzles=[])), "should be non-empty"),
])
def test_bad_packs(tmp_path, doc, message):
    errors = check(tmp_path, doc)
    assert any(message in e for e in errors), errors


def test_reference_matches_the_kit():
    """schema/packet-builder.json and tools/packetkit both come from ForgeRange.
    If this fails, copy both again (see tools/packetkit/README.md)."""
    assert load_reference() == kit_reference()


def test_schema_layer_list_matches_the_kit():
    schema = json.loads((REPO / "schema" / "packet-builder.schema.json").read_text())
    assert schema["$defs"]["layers"]["items"]["enum"] == [layer["key"] for layer in kit_reference()["layers"]]


def test_sample_is_a_real_try():
    text = sample(builder(), seed=5)
    assert "== syn-ack: Answer the SYN" in text and "Flags=SYN, ACK" in text and "[any]" in text
    assert sample(builder(), seed=6) != text
