"""Check and try packet builder packs (packs of type packets).

tools/packetkit/ is a copy of ForgeRange's packet builder engine (standard
library only). So the checks here are ForgeRange's own checks, and a try
here is the same kind of try a student gets:

    python tools/validate.py --show packets-tcp-handshake            # one try, seed 1
    python tools/validate.py --show packets-tcp-handshake --seed 7   # another try

schema/packet-builder.json lists every layer, field and choice. ForgeRange
makes that file and the kit; don't edit either by hand.
"""

from __future__ import annotations

import json
from pathlib import Path

from packetkit import builder as kit
from packetkit.fields import reference

ROOT = Path(__file__).resolve().parent.parent
REFERENCE_FILE = ROOT / "schema" / "packet-builder.json"


def kit_reference() -> dict:
    """What schema/packet-builder.json should hold (the kit's own list)."""
    return {"engine": kit.TAG, **reference()}


def load_reference(path: Path = REFERENCE_FILE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _no_refs(value, errors, where) -> None:
    """Framework IDs are checked by the JSON schema and check_attack.py."""


def builder_errors(doc: dict, where: str) -> list[str]:
    """ForgeRange's checks: real layers and fields, every {name} known, and
    8 sample tries where every value must fit its field."""
    folder = where.removesuffix("/builder.json")
    _, _, errors = kit.check_builder(doc, folder, _no_refs)
    return errors


def sample(doc: dict, seed: int = 1) -> str:
    """One real try, answers included. Every seed is a different try."""
    settings, puzzles, errors = kit.check_builder(doc, "builder", _no_refs)
    if errors:
        return "\n".join(f"ERROR {e}" for e in errors)
    return kit.text_view(kit.make_try(settings, puzzles, seed))
