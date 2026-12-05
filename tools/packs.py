"""Read and check the learning packs in this repo.

Used by validate.py, build_catalog.py and the tests. Needs Python 3.10+
and the jsonschema package (pip install -r tools/requirements.txt).
"""

from __future__ import annotations

import json
import re
from datetime import date, timedelta
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from netmap import map_errors
from packets import builder_errors
from pcap import exercise_errors

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = ROOT / "schema"

# What each pack type keeps its items in, and the schema for that file.
TYPE_FILES = {
    "flashcards": ("cards.json", "flashcards.schema.json", "cards"),
    "pcap": ("exercise.json", "pcap-exercise.schema.json", "questions"),
    "netmap": ("map.json", "netmap.schema.json", "questions"),
    "packets": ("builder.json", "packet-builder.schema.json", "puzzles"),  # a build map has "goals" instead
}

MAX_IMAGE_BYTES = 1_000_000

# Pictures must really be what their name says (ForgeRange checks this too).
# No SVG: it can carry scripts.
MAGIC = {"png": b"\x89PNG\r\n\x1a\n", "jpg": b"\xff\xd8\xff", "jpeg": b"\xff\xd8\xff", "webp": b"RIFF"}

# Text is shown as plain text. HTML tags are refused so nobody thinks
# they work (and so nothing can sneak a script in). "a < b" is fine.
HTML_TAG = re.compile(r"<\s*[A-Za-z!/]")


def load_json(path: Path) -> object:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def schema_registry() -> Registry:
    """All schemas, so one can point at another ($ref)."""
    registry = Registry()
    for path in sorted(SCHEMA_DIR.glob("*.schema.json")):
        schema = load_json(path)
        resource = Resource.from_contents(schema)
        registry = registry.with_resource(schema["$id"], resource)
    return registry


def validator(name: str) -> Draft202012Validator:
    schema = load_json(SCHEMA_DIR / name)
    return Draft202012Validator(schema, registry=schema_registry())


def schema_errors(data: object, schema_name: str, where: str) -> list[str]:
    errors = []
    for error in validator(schema_name).iter_errors(data):
        spot = "/".join(str(part) for part in error.absolute_path) or "(top)"
        errors.append(f"{where}: {spot}: {error.message}")
    return errors


def text_errors(items: list[dict], where: str, fields=("front", "back", "hint", "image_alt"),
                what: str = "card") -> list[str]:
    errors = []
    for item in items:
        for field in fields:
            value = item.get(field)
            if isinstance(value, str) and HTML_TAG.search(value):
                errors.append(f"{where}: {what} {item.get('id')}: {field} has an HTML tag. Use plain text.")
    return errors


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def release_errors(pack: dict, where: str) -> list[str]:
    """The release details must agree: changes newest first, its first entry is
    this version and this release date, and no date is in the future."""
    errors: list[str] = []
    changes = pack["changes"]
    first = changes[0]
    if first["version"] != pack["version"]:
        errors.append(f"{where}: changes starts with {first['version']} but version is {pack['version']}. "
                      "Add an entry for the new version at the top of changes.")
    if first["date"] != pack["released"]:
        errors.append(f"{where}: released is {pack['released']} but the newest entry in changes says {first['date']}.")
    for newer, older in zip(changes, changes[1:]):
        if _version_key(newer["version"]) <= _version_key(older["version"]):
            errors.append(f"{where}: changes must go newest first ({newer['version']} comes before {older['version']}).")
        if newer["date"] < older["date"]:
            errors.append(f"{where}: changes {newer['version']} is dated before {older['version']}.")
    if pack["released"] > (date.today() + timedelta(days=1)).isoformat():
        errors.append(f"{where}: released {pack['released']} is in the future.")
    return errors


def check_pack(pack_dir: Path) -> tuple[dict | None, list[str]]:
    """Check one pack folder (packs/<type>/<id>). Returns (summary for the catalog, errors)."""
    kind = pack_dir.parent.name
    where = f"{kind}/{pack_dir.name}"
    pack_file = pack_dir / "pack.json"
    if not pack_file.is_file():
        return None, [f"{where}: no pack.json"]
    try:
        pack = load_json(pack_file)
    except json.JSONDecodeError as error:
        return None, [f"{where}/pack.json: not valid JSON: {error}"]

    errors = schema_errors(pack, "pack.schema.json", f"{where}/pack.json")
    if errors:
        return None, errors
    if pack["id"] != pack_dir.name:
        errors.append(f"{where}/pack.json: id is {pack['id']!r} but the folder is {pack_dir.name!r}. They must match.")
    if pack["type"] != kind:
        errors.append(f"{where}/pack.json: type is {pack['type']!r} but the pack is in packs/{kind}/. "
                      f"Move it to packs/{pack['type']}/.")
        return None, errors

    errors += release_errors(pack, f"{where}/pack.json")

    items_name, items_schema, items_key = TYPE_FILES[pack["type"]]
    items_file = pack_dir / items_name
    if not items_file.is_file():
        return None, errors + [f"{where}: a {pack['type']} pack needs {items_name}"]
    try:
        items_doc = load_json(items_file)
    except json.JSONDecodeError as error:
        return None, errors + [f"{where}/{items_name}: not valid JSON: {error}"]

    item_errors = schema_errors(items_doc, items_schema, f"{where}/{items_name}")
    if item_errors:
        return None, errors + item_errors
    items = items_doc[items_key] if items_key in items_doc else items_doc.get("goals", [])

    if pack["type"] == "netmap":
        errors += map_errors(items_doc, f"{where}/{items_name}")
        errors += text_errors(items, f"{where}/{items_name}", ("ask", "hint", "explain", "text"), "question")
        return _summary(pack, pack_dir, items), errors

    if pack["type"] == "packets":
        errors += builder_errors(items_doc, f"{where}/{items_name}")
        errors += text_errors(items, f"{where}/{items_name}", ("title", "ask", "hint", "explain"), "puzzle")
        if items_doc.get("intro") and HTML_TAG.search(items_doc["intro"]):
            errors.append(f"{where}/{items_name}: intro has an HTML tag. Use plain text.")
        return _summary(pack, pack_dir, items), errors

    if pack["type"] == "pcap":
        errors += exercise_errors(items_doc, f"{where}/{items_name}")
        errors += text_errors(items, f"{where}/{items_name}", ("ask", "hint", "explain"), "question")
        if items_doc.get("intro") and HTML_TAG.search(items_doc["intro"]):
            errors.append(f"{where}/{items_name}: intro has an HTML tag. Use plain text.")
        return _summary(pack, pack_dir, items), errors

    seen: set[str] = set()
    for item in items:
        if item["id"] in seen:
            errors.append(f"{where}/{items_name}: card id {item['id']!r} is used twice")
        seen.add(item["id"])
        image = item.get("image")
        if image:
            image_path = pack_dir / image
            if not image_path.is_file():
                errors.append(f"{where}/{items_name}: card {item['id']}: missing picture {image}")
            elif image_path.stat().st_size > MAX_IMAGE_BYTES:
                errors.append(f"{where}/{items_name}: card {item['id']}: {image} is over 1 MB")
            elif not image_path.read_bytes().startswith(MAGIC[image.rsplit(".", 1)[-1]]):
                errors.append(f"{where}/{items_name}: card {item['id']}: {image} is not a real picture of that type")
    errors += text_errors(items, f"{where}/{items_name}")
    return _summary(pack, pack_dir, items), errors


def _summary(pack: dict, pack_dir: Path, items: list) -> dict:
    return {
        "id": pack["id"],
        "type": pack["type"],
        "title": pack["title"],
        "summary": pack["summary"],
        "version": pack["version"],
        "released": pack["released"],
        "level": pack["level"],
        "minutes": pack["minutes"],
        "frameworks": pack.get("frameworks", []),
        "tags": pack.get("tags", []),
        "publisher": pack["publisher"],
        "authors": pack.get("authors", []),
        "license": pack.get("license", "CC-BY-SA-4.0"),
        "path": f"packs/{pack_dir.parent.name}/{pack_dir.name}",
        "items": len(items),
    }


def _folders(parent: Path) -> list[Path]:
    return sorted(p for p in parent.iterdir() if p.is_dir() and not p.name.startswith("."))


def pack_dirs(packs_dir: Path) -> tuple[list[Path], list[str]]:
    """Every pack folder: packs/<type>/<id>. A folder in packs/ must be a pack type
    (flashcards, pcap, ...). Returns (pack folders, errors)."""
    found: list[Path] = []
    errors: list[str] = []
    for kind_dir in _folders(packs_dir):
        if kind_dir.name not in TYPE_FILES:
            hint = " (packs now go in packs/<type>/<id>/)" if (kind_dir / "pack.json").is_file() else ""
            errors.append(f"packs/{kind_dir.name}: not a pack type. Use one of: {', '.join(TYPE_FILES)}{hint}")
            continue
        found += _folders(kind_dir)
    return found, errors


def check_all(root: Path = ROOT) -> tuple[dict, list[str]]:
    """Check every pack. Returns (the catalog it makes, all errors)."""
    packs = []
    dirs, errors = pack_dirs(root / "packs")
    ids: dict[str, str] = {}
    for pack_dir in dirs:
        # A pack id is unique across every type: ForgeRange keys packs by it.
        if pack_dir.name in ids:
            errors.append(f"{pack_dir.parent.name}/{pack_dir.name}: the id {pack_dir.name!r} is also used in "
                          f"packs/{ids[pack_dir.name]}/. Pack ids must be unique.")
            continue
        ids[pack_dir.name] = pack_dir.parent.name
        summary, pack_errors = check_pack(pack_dir)
        errors += pack_errors
        if summary and not pack_errors:
            packs.append(summary)
    catalog = {"schema": 1, "packs": packs}
    errors += schema_errors(catalog, "catalog.schema.json", "catalog")
    return catalog, errors


def catalog_text(catalog: dict) -> str:
    return json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
