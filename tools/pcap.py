"""Check PCAP exercises (packs of type pcap) against the scenario list.

The scenarios themselves (the code that makes the captures) live in
ForgeRange. schema/pcap-scenarios.json is ForgeRange's list of them: every
option with its limits, and every fact a question may use. ForgeRange makes
that file (scripts/pcap_exercise.py manifest), so don't edit it by hand.

ForgeRange checks the same rules when a teacher loads a pack, and one more:
it makes a few sample captures to be sure no question's wording can show
its own answer.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS_FILE = ROOT / "schema" / "pcap-scenarios.json"

PLACEHOLDER = re.compile(r"\{([a-z][a-z0-9_]*)\}")


def load_scenarios(path: Path = SCENARIOS_FILE) -> dict[str, dict]:
    import json

    data = json.loads(path.read_text(encoding="utf-8"))
    return {s["key"]: s for s in data["scenarios"]}


def _available(fact: dict, options: dict) -> bool:
    needs = fact.get("needs")
    return needs is None or options.get(needs) is True


def option_errors(scenario: dict, options: dict, where: str) -> list[str]:
    errors = []
    specs = {o["name"]: o for o in scenario["options"]}
    for name, value in options.items():
        spec = specs.get(name)
        if spec is None:
            errors.append(f"{where}: options: {scenario['key']} has no option {name!r} "
                          f"(it has: {', '.join(specs)})")
            continue
        if spec["kind"] == "bool":
            if not isinstance(value, bool):
                errors.append(f"{where}: options: {name} must be true or false")
            continue
        low, high = (value["min"], value["max"]) if isinstance(value, dict) else (value, value)
        if any(isinstance(n, bool) or not isinstance(n, int) or not spec["min"] <= n <= spec["max"]
               for n in (low, high)):
            errors.append(f"{where}: options: {name} must be a whole number from {spec['min']} to {spec['max']}")
        elif low > high:
            errors.append(f"{where}: options: {name} min is bigger than max")
    return errors


def exercise_errors(doc: dict, where: str, scenarios: dict[str, dict] | None = None) -> list[str]:
    """Rules the JSON schema can't express. Run after the schema check."""
    scenarios = scenarios or load_scenarios()
    scenario = scenarios.get(doc["scenario"])
    if scenario is None:
        return [f"{where}: scenario {doc['scenario']!r} is not one ForgeRange has ({', '.join(scenarios)})"]
    options = doc.get("options", {})
    errors = option_errors(scenario, options, where)
    facts = {f["name"]: f for f in scenario["facts"]}

    seen: set[str] = set()
    for question in doc["questions"]:
        spot = f"{where}: question {question['id']}"
        if question["id"] in seen:
            errors.append(f"{spot}: id is used twice")
        seen.add(question["id"])
        answer = facts.get(question["answer"])
        if answer is None:
            errors.append(f"{spot}: answer {question['answer']!r} is not a fact of {scenario['key']}. "
                          f"See schema/pcap-scenarios.json.")
        elif not _available(answer, options):
            errors.append(f"{spot}: the fact {answer['name']} needs \"{answer['needs']}\": true in options")
        for part in ("ask", "hint", "explain"):
            text = question.get(part)
            if text is None:
                continue
            leftover = PLACEHOLDER.sub("", text)
            if "{" in leftover or "}" in leftover:
                errors.append(f"{spot}: {part} has a {{ or }} that is not a {{fact_name}}")
            for name in PLACEHOLDER.findall(text):
                fact = facts.get(name)
                if fact is None:
                    errors.append(f"{spot}: {part} uses {{{name}}}, which is not a fact of {scenario['key']}")
                elif not _available(fact, options):
                    errors.append(f"{spot}: {part} uses {{{name}}}, which needs \"{fact['needs']}\": true in options")
                elif part != "explain" and name == question["answer"]:
                    errors.append(f"{spot}: {part} shows {{{name}}}, which is the answer")
    return errors


def sample(doc: dict, scenarios: dict[str, dict] | None = None) -> str:
    """The questions with each fact's example value filled in, to read
    them the way a student would. (Real captures differ every try.)"""
    scenarios = scenarios or load_scenarios()
    scenario = scenarios[doc["scenario"]]
    facts = {f["name"]: f for f in scenario["facts"]}

    def fill(text: str) -> str:
        return PLACEHOLDER.sub(lambda m: facts[m.group(1)]["example"] if m.group(1) in facts else m.group(0), text)

    lines = []
    if doc.get("intro"):
        lines += [fill(doc["intro"]), ""]
    for number, question in enumerate(doc["questions"], start=1):
        fact = facts.get(question["answer"], {})
        lines.append(f"{number}. {fill(question['ask'])}  [{question.get('points', 1)} pt]")
        if fact.get("choices"):
            lines.append(f"   choices: {', '.join(fact['choices'])}")
        lines.append(f"   answer (example): {fact.get('example', '?')}")
        if question.get("hint"):
            lines.append(f"   hint:    {fill(question['hint'])}")
        lines.append(f"   explain: {fill(question['explain'])}")
        lines.append("")
    return "\n".join(lines)
