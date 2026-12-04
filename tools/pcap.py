"""Check and try PCAP exercises (packs of type pcap).

tools/pcapkit/ is a copy of ForgeRange's capture engine (standard library
only). So the checks here are ForgeRange's own checks, and a try here makes
the same kind of capture a student gets:

    python tools/validate.py --show pcap-http-login              # one try, seed 1
    python tools/validate.py --show pcap-http-login --seed 7 --out try7.pcap

An exercise either names a built-in scenario ("scenario": "arp") or brings
its own traffic ("traffic": a recipe of hosts, values, steps and facts).
schema/pcap-scenarios.json lists the scenarios and everything a recipe can
use. ForgeRange makes that file and the kit; don't edit either by hand.
"""

from __future__ import annotations

import json
from pathlib import Path

from pcapkit import exercise as kit
from pcapkit.registry import SCENARIOS, generate_for, scenario_for
from pcapkit.scenarios import manifest
from pcapkit.trace import pcap_bytes

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS_FILE = ROOT / "schema" / "pcap-scenarios.json"


def load_scenarios(path: Path = SCENARIOS_FILE) -> dict[str, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {s["key"]: s for s in data["scenarios"]}


def kit_manifest() -> dict:
    """What schema/pcap-scenarios.json should hold (the kit's own list)."""
    return manifest(SCENARIOS)


def _no_refs(value, errors, where) -> None:
    """Framework IDs are checked by the JSON schema and check_attack.py."""


def exercise_errors(doc: dict, where: str) -> list[str]:
    """ForgeRange's checks: a known scenario and options, or a recipe that
    builds; every {fact} real; and 8 sample captures, so a question never
    shows its own answer and every recipe fact is really in its frame."""
    folder = where.removesuffix("/exercise.json")
    _, _, errors = kit.check_exercise(doc, folder, _no_refs)
    return errors


def sample(doc: dict, seed: int = 1, out: Path | None = None) -> str:
    """One real try: the frames, then each question with its answer and
    where it is. Every seed gives a different capture, like every try."""
    settings, questions, errors = kit.check_exercise(doc, "exercise", _no_refs)
    if errors:
        return "\n".join(f"ERROR {e}" for e in errors)
    scenario = scenario_for(settings)
    made = generate_for(scenario, settings.get("options"), seed)
    lines = [f"seed {seed}: {len(made.frames)} frames", ""]
    first = made.frames[0].time_us if made.frames else 0
    for frame in made.frames:
        label = f"  [{frame.label}]" if frame.label else ""
        lines.append(f"{frame.number:4} {(frame.time_us - first) / 1e6:9.6f}  {frame.source:15} -> "
                     f"{frame.destination:15} {frame.protocol:8} {frame.info}{label}")
    lines.append("")
    if settings.get("intro"):
        lines += [settings["intro"], ""]
    for number, question in enumerate(questions, start=1):
        fact = made.facts[question["answer"]]
        spec = scenario.fact(question["answer"])
        lines.append(f"{number}. {kit.render(question['ask'], made.facts)}  [{question.get('points', 1)} pt]")
        if spec.choices:
            lines.append(f"   choices: {', '.join(spec.choices)}")
        lines.append(f"   answer:  {fact.value}")
        if fact.frame:
            lines.append(f"   where:   frame {fact.frame}, {fact.field}")
        if fact.filter:
            lines.append(f"   filter:  {fact.filter}")
        if question.get("hint"):
            lines.append(f"   hint:    {kit.render(question['hint'], made.facts)}")
        lines.append(f"   explain: {kit.render(question['explain'], made.facts)}")
        lines.append("")
    if out:
        Path(out).write_bytes(pcap_bytes(made.frames))
        lines.append(f"wrote {out} (open it in Wireshark)")
    return "\n".join(lines)
