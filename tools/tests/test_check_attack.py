"""check_attack.py with a tiny made-up ATT&CK bundle (no internet)."""

import json
import subprocess
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "check_attack.py"


def technique(stix_id, ext_id, name, revoked=False):
    return {"type": "attack-pattern", "id": stix_id, "name": name, "revoked": revoked,
            "external_references": [{"source_name": "mitre-attack", "external_id": ext_id}]}


def make(tmp_path, refs):
    stix = tmp_path / "stix"
    stix.mkdir()
    bundle = {"objects": [
        technique("attack-pattern--1", "T1046", "Network Service Discovery"),
        technique("attack-pattern--2", "T1070.001", "Clear Windows Event Logs", revoked=True),
        technique("attack-pattern--3", "T1685.005", "Clear Windows Event Logs"),
        {"type": "relationship", "id": "relationship--1", "relationship_type": "revoked-by",
         "source_ref": "attack-pattern--2", "target_ref": "attack-pattern--3"},
    ]}
    (stix / "enterprise-attack.json").write_text(json.dumps(bundle))
    pack = tmp_path / "repo" / "packs" / "flashcards" / "demo"
    pack.mkdir(parents=True)
    (pack / "pack.json").write_text(json.dumps({"frameworks": refs}))
    return subprocess.run([sys.executable, str(TOOL), "--stix", str(stix), "--root", str(tmp_path / "repo")],
                          capture_output=True, text=True)


def test_current_ids_pass(tmp_path):
    result = make(tmp_path, ["attack:T1046", "cte:502"])
    assert result.returncode == 0, result.stdout
    assert "OK" in result.stdout


def test_retired_and_unknown_ids_fail(tmp_path):
    result = make(tmp_path, ["attack:T1070.001", "attack:T9999"])
    assert result.returncode == 1
    assert "Use attack:T1685.005 instead" in result.stdout
    assert "attack:T9999 is not in ATT&CK" in result.stdout
