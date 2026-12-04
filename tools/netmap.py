"""Check and try network map exercises (packs of type netmap).

tools/netmapkit/ is a copy of ForgeRange's network map engine (standard
library only). So the checks here are ForgeRange's own checks, and a try
here has the same addresses a student would get with that seed:

    python tools/validate.py --show netmap-team-network              # one try, seed 1
    python tools/validate.py --show netmap-team-network --seed 7     # another try

A map is either "read" (questions about a map, new addresses every try)
or "build" (drag parts into zones and cable them; goals are rules).
See NETMAP-AUTHORING.md. ForgeRange makes the kit; don't edit it by hand.
"""

from __future__ import annotations

from netmapkit.build import evaluate
from netmapkit.check import check_map, read_settings, render
from netmapkit.readmap import check_read_shape, make


def _no_refs(value, errors, where) -> None:
    """Framework IDs are checked by the JSON schema and check_attack.py."""


def map_errors(doc: dict, where: str) -> list[str]:
    """ForgeRange's checks: every id and reference, 8 sample tries (every
    address fits, every {fact} is there, no question shows its answer), and
    for a build map, that the solution meets every goal."""
    folder = where.removesuffix("/map.json")
    _, _, errors = check_map(doc, folder, _no_refs)
    return errors


def sample(doc: dict, seed: int = 1) -> str:
    """One real try. Read map: every address, then each question with its
    answer. Build map: each goal, and whether the solution meets it."""
    settings, items, errors = check_map(doc, "map", _no_refs)
    if errors:
        return "\n".join(f"ERROR {e}" for e in errors)
    if settings["mode"] == "build":
        results = evaluate(settings, items, settings["solution"])
        lines = [f"build map: {len(settings['parts'])} parts, {settings.get('checks', 3)} checks", ""]
        lines += [f"[{'ok' if results[g['id']] else '--'}] {g['text']}" for g in items]
        return "\n".join(lines)
    made = make(settings, seed)
    lines = [f"seed {seed}: values {made.values}", ""]
    for net_id, net in made.networks.items():
        lines.append(f"  network {net_id:14} {net['cidr']}")
    for dev in made.devices:
        ports = ", ".join(f"{p.net} {p.ip}/{p.prefix}" + (" (hidden)" if p.hidden else "") for p in dev.ports)
        you = " (you)" if dev.you else ""
        lines.append(f"  {dev.name + you:16} {dev.kind:9} {dev.zone or '-':9} {ports}")
    lines.append("")
    if settings.get("intro"):
        lines += [settings["intro"], ""]
    for number, question in enumerate(items, start=1):
        fact = made.facts[question["answer"]]
        lines.append(f"{number}. {render(question['ask'], made.facts)}  [{question.get('points', 1)} pt]")
        if fact.kind == "device":
            lines.append("   (answered by clicking a device on the map)")
        if fact.choices:
            lines.append(f"   choices: {', '.join(fact.choices)}")
        lines.append(f"   answer:  {fact.shown}")
        if question.get("hint"):
            lines.append(f"   hint:    {render(question['hint'], made.facts)}")
        lines.append(f"   explain: {render(question['explain'], made.facts)}")
        lines.append("")
    return "\n".join(lines)


def facts(doc: dict, seed: int = 1) -> str:
    """Every fact a question on this read map may use, with its value in
    one try. Works before any question is written."""
    if doc.get("mode") != "read":
        return "ERROR --facts is for read maps"
    errors = check_read_shape(doc, "map.json")
    if errors:
        return "\n".join(f"ERROR {e}" for e in errors)
    made = make(read_settings(doc), seed)
    width = max(len(name) for name in made.facts)
    return "\n".join(f"{{{name}}}".ljust(width + 3) + f"{fact.kind:7} {fact.shown}"
                     + (f"   choices: {', '.join(fact.choices)}" if fact.choices else "")
                     for name, fact in sorted(made.facts.items()))
