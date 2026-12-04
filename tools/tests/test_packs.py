"""Tests for the pack checker. The packs here are made up for the tests
and live only in temporary folders: this repo ships no test content."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from packs import ROOT, catalog_text, check_all  # noqa: E402


def write(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def good_pack(pack_id: str = "test-deck") -> dict:
    return {
        "schema": 1,
        "id": pack_id,
        "type": "flashcards",
        "title": "Test deck",
        "summary": "Only for the tests.",
        "version": "1.0.0",
        "level": "intro",
        "minutes": 5,
        "frameworks": ["attack:T1046", "d3fend:D3-NTA", "cwe:CWE-79"],
        "released": "2026-11-01",
        "publisher": "Test School",
        "changes": [{"version": "1.0.0", "date": "2026-11-01", "notes": "First release."}],
    }


def good_cards() -> dict:
    return {"cards": [{"id": "one", "front": "Q?", "back": "A.", "frameworks": ["attack:T1046.001"]}]}


def make_repo(tmp_path: Path, pack: dict, cards: dict | None) -> Path:
    folder = tmp_path / "packs" / "flashcards" / "test-deck"
    folder.mkdir(parents=True)
    write(folder / "pack.json", pack)
    if cards is not None:
        write(folder / "cards.json", cards)
    return tmp_path


def test_this_repo_is_valid():
    catalog, errors = check_all(ROOT)
    assert errors == []
    assert (ROOT / "catalog.json").read_text(encoding="utf-8") == catalog_text(catalog)


def test_good_pack_makes_catalog_entry(tmp_path):
    catalog, errors = check_all(make_repo(tmp_path, good_pack(), good_cards()))
    assert errors == []
    assert catalog["packs"][0]["id"] == "test-deck"
    assert catalog["packs"][0]["items"] == 1
    assert catalog["packs"][0]["path"] == "packs/flashcards/test-deck"


def test_folder_must_match_id(tmp_path):
    _, errors = check_all(make_repo(tmp_path, good_pack("other-name"), good_cards()))
    assert any("must match" in e for e in errors)


def test_bad_framework_id(tmp_path):
    pack = good_pack()
    pack["frameworks"] = ["attack:T46"]
    _, errors = check_all(make_repo(tmp_path, pack, good_cards()))
    assert errors


def test_every_framework_family_is_accepted(tmp_path):
    pack = good_pack()
    pack["frameworks"] = [
        "attack:T1059.001", "attack:TA0001", "attack:M1031", "attack:DS0029", "attack:DET0001",
        "d3fend:D3-NTA", "car:CAR-2013-05-004", "engage:EAC0001", "atlas:AML.T0043.000",
        "atlas:AML.TA0002", "capec:CAPEC-66", "cwe:CWE-79",
    ]
    _, errors = check_all(make_repo(tmp_path, pack, good_cards()))
    assert errors == []


def test_own_framework_ids_are_accepted(tmp_path):
    pack = good_pack()
    pack["frameworks"] = ["cte:502", "cte:1006", "attack:T1046"]
    _, errors = check_all(make_repo(tmp_path, pack, good_cards()))
    assert errors == []


def test_mitre_keys_stay_strict(tmp_path):
    for n, bad in enumerate(["attack:502", "cwe:79", "CTE:502", "c:1", "cte:"]):
        pack = good_pack()
        pack["frameworks"] = [bad]
        _, errors = check_all(make_repo(tmp_path / str(n), pack, good_cards()))
        assert errors, bad


def test_cards_file_needed(tmp_path):
    _, errors = check_all(make_repo(tmp_path, good_pack(), None))
    assert any("needs cards.json" in e for e in errors)


def test_duplicate_card_ids(tmp_path):
    cards = {"cards": [{"id": "x", "front": "a", "back": "b"}, {"id": "x", "front": "c", "back": "d"}]}
    _, errors = check_all(make_repo(tmp_path, good_pack(), cards))
    assert any("used twice" in e for e in errors)


def test_html_refused_but_less_than_ok(tmp_path):
    cards = {"cards": [{"id": "x", "front": "is 2 < 3?", "back": "<b>yes</b>"}]}
    _, errors = check_all(make_repo(tmp_path, good_pack(), cards))
    assert len(errors) == 1 and "back has an HTML tag" in errors[0]


def test_missing_image_and_alt(tmp_path):
    cards = {"cards": [{"id": "x", "front": "a", "back": "b", "image": "images/net.png"}]}
    _, errors = check_all(make_repo(tmp_path, good_pack(), cards))
    assert any("image_alt" in e for e in errors)
    cards["cards"][0]["image_alt"] = "A small network"
    _, errors = check_all(make_repo(tmp_path / "2", good_pack(), cards))
    assert any("missing picture" in e for e in errors)


def test_unknown_field_refused(tmp_path):
    pack = good_pack()
    pack["grade"] = 100
    _, errors = check_all(make_repo(tmp_path, pack, good_cards()))
    assert errors


def test_pictures_must_be_real(tmp_path):
    cards = {"cards": [{"id": "x", "front": "a", "back": "b", "image": "images/net.png", "image_alt": "A net"}]}
    repo = make_repo(tmp_path, good_pack(), cards)
    picture = repo / "packs" / "flashcards" / "test-deck" / "images" / "net.png"
    picture.parent.mkdir()
    picture.write_bytes(b"<html>not a picture</html>")
    _, errors = check_all(repo)
    assert any("not a real picture" in e for e in errors)
    picture.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 10)
    _, errors = check_all(repo)
    assert errors == []


def test_svg_refused(tmp_path):
    cards = {"cards": [{"id": "x", "front": "a", "back": "b", "image": "images/net.svg", "image_alt": "A net"}]}
    _, errors = check_all(make_repo(tmp_path, good_pack(), cards))
    assert errors


def test_type_must_match_its_folder(tmp_path):
    pack = good_pack()
    pack["type"] = "pcap"
    _, errors = check_all(make_repo(tmp_path, pack, good_cards()))
    assert any("Move it to packs/pcap/" in e for e in errors)


def test_old_layout_is_refused_with_a_hint(tmp_path):
    write(tmp_path / "packs" / "old-deck" / "pack.json", good_pack("old-deck"))
    _, errors = check_all(tmp_path)
    assert any("packs/old-deck: not a pack type" in e and "packs/<type>/<id>/" in e for e in errors)


def test_pack_ids_are_unique_across_types(tmp_path):
    make_repo(tmp_path, good_pack(), good_cards())
    write(tmp_path / "packs" / "pcap" / "test-deck" / "pack.json", good_pack())
    _, errors = check_all(tmp_path)
    assert any("must be unique" in e for e in errors)


def test_release_details_must_agree(tmp_path):
    pack = good_pack()
    pack["version"] = "1.1.0"
    pack["released"] = "2026-11-20"
    pack["changes"] = [{"version": "1.0.0", "date": "2026-11-01", "notes": "First."},
                       {"version": "1.1.0", "date": "2026-11-20", "notes": "More."}]
    _, errors = check_all(make_repo(tmp_path, pack, good_cards()))
    assert any("changes starts with 1.0.0 but version is 1.1.0" in e for e in errors)
    assert any("newest first" in e for e in errors)
    assert any("released is 2026-11-20 but the newest entry in changes says 2026-11-01" in e for e in errors)


def test_a_new_version_with_its_notes(tmp_path):
    pack = good_pack()
    pack["version"] = "1.1.0"
    pack["released"] = "2026-11-20"
    pack["changes"].insert(0, {"version": "1.1.0", "date": "2026-11-20", "notes": "Five new cards."})
    catalog, errors = check_all(make_repo(tmp_path, pack, good_cards()))
    assert errors == []
    entry = catalog["packs"][0]
    assert (entry["released"], entry["publisher"], entry["license"]) == ("2026-11-20", "Test School", "CC-BY-SA-4.0")


def test_publisher_and_release_are_required(tmp_path):
    pack = good_pack()
    del pack["publisher"], pack["changes"]
    _, errors = check_all(make_repo(tmp_path, pack, good_cards()))
    assert any("publisher" in e for e in errors) and any("changes" in e for e in errors)


def test_release_date_not_in_the_future(tmp_path):
    pack = good_pack()
    pack["released"] = pack["changes"][0]["date"] = "2099-01-01"
    _, errors = check_all(make_repo(tmp_path, pack, good_cards()))
    assert any("in the future" in e for e in errors)
