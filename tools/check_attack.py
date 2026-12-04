"""Check every attack: ID in the packs against MITRE's current ATT&CK data.

    python tools/check_attack.py                  # downloads the data (about 60 MB)
    python tools/check_attack.py --stix DIR       # or use files you already have

It reports IDs that MITRE does not have, and IDs MITRE has retired
(revoked or deprecated), with the ID that replaced them when there is one.
Exit code 0 = all good, 1 = something to fix. Needs internet unless --stix.

The format checker (validate.py) can't do this: it only knows what an ID
looks like, not whether MITRE still uses it.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://raw.githubusercontent.com/mitre-attack/attack-stix-data/master"
DOMAINS = ["enterprise-attack", "mobile-attack", "ics-attack"]
SOURCES = {"mitre-attack", "mitre-mobile-attack", "mitre-ics-attack"}


def load_bundle(domain: str, stix_dir: Path | None) -> dict:
    if stix_dir:
        path = stix_dir / f"{domain}.json"
        if not path.is_file():
            print(f"(no {path.name} in {stix_dir}, skipping {domain})")
            return {"objects": []}
        return json.loads(path.read_text(encoding="utf-8"))
    url = f"{BASE}/{domain}/{domain}.json"
    print(f"downloading {url}")
    with urllib.request.urlopen(url, timeout=120) as response:
        return json.load(response)


def external_id(obj: dict) -> str | None:
    for ref in obj.get("external_references", []):
        if ref.get("source_name") in SOURCES and ref.get("external_id"):
            return ref["external_id"]
    return None


def read_catalog(stix_dir: Path | None) -> tuple[dict[str, tuple[str, bool]], dict[str, str]]:
    """ID -> (name, retired), and retired ID -> replacement ID."""
    items: dict[str, tuple[str, bool]] = {}
    replaced_by: dict[str, str] = {}
    for domain in DOMAINS:
        objects = load_bundle(domain, stix_dir)["objects"]
        by_stix_id = {obj["id"]: obj for obj in objects}
        for obj in objects:
            ext = external_id(obj)
            if not ext:
                continue
            retired = bool(obj.get("revoked") or obj.get("x_mitre_deprecated"))
            # The same ID can show up in more than one domain: a current one wins.
            if ext not in items or not retired:
                items[ext] = (obj.get("name", ""), retired)
        for obj in objects:
            if obj.get("type") == "relationship" and obj.get("relationship_type") == "revoked-by":
                old = by_stix_id.get(obj["source_ref"])
                new = by_stix_id.get(obj["target_ref"])
                if old and new and external_id(old) and external_id(new):
                    replaced_by[external_id(old)] = external_id(new)
    return items, replaced_by


def used_ids(root: Path) -> dict[str, list[str]]:
    """attack ID -> where it is used (pack/card)."""
    used: dict[str, list[str]] = {}
    for pack_dir in sorted((root / "packs").glob("*/*")):
        if not pack_dir.is_dir():
            continue
        for name in ("pack.json", "cards.json", "exercise.json"):
            path = pack_dir / name
            if not path.is_file():
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            entries = data.get("cards") or data.get("questions") or [data]
            for entry in entries:
                where = pack_dir.name if name == "pack.json" else f"{pack_dir.name}/{entry.get('id')}"
                for ref in entry.get("frameworks", []):
                    if ref.startswith("attack:"):
                        used.setdefault(ref[len("attack:"):], []).append(where)
    return used


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stix", type=Path, help="folder holding enterprise-attack.json, mobile-attack.json, ics-attack.json")
    parser.add_argument("--root", type=Path, default=ROOT, help="repo folder")
    args = parser.parse_args()

    used = used_ids(args.root)
    if not used:
        print("No attack: IDs in any pack.")
        return 0
    items, replaced_by = read_catalog(args.stix)

    problems = 0
    for ext in sorted(used):
        where = ", ".join(used[ext][:5]) + (" ..." if len(used[ext]) > 5 else "")
        if ext not in items:
            print(f"ERROR attack:{ext} is not in ATT&CK. Used in: {where}")
            problems += 1
        elif items[ext][1]:
            hint = f" Use attack:{replaced_by[ext]} instead." if ext in replaced_by else ""
            print(f"ERROR attack:{ext} ({items[ext][0]}) is retired.{hint} Used in: {where}")
            problems += 1
    if problems:
        print(f"{problems} problem(s).")
        return 1
    print(f"OK: all {len(used)} attack: IDs are current.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
