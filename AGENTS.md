# Instructions for AI tools

You are helping write learning content for this repo: flash card packs and packet capture (PCAP)
exercises for a high school computer networking and security class. This file is your checklist.
Read these first, in order:

1. [AUTHORING.md](AUTHORING.md): how cards are written (voice, reading level, card shape, safety, framework IDs).
2. [packs/README.md](packs/README.md): the file format and the rules that protect student progress.
   For a PCAP exercise, also [PCAP-AUTHORING.md](PCAP-AUTHORING.md).
3. [README.md](README.md): framework ID prefixes and the list of packs that exist.
4. Two finished packs, as examples of the style: `packs/flashcards/ports-and-services/` and `packs/flashcards/defend-and-detect/`.

## Making a new pack

1. **Pick one topic** the teacher asked for. Check README.md's pack table so you don't repeat a pack.
   If a topic overlaps an existing pack, cover what it does not.
2. **Make the folder** `packs/flashcards/<id>/` with `pack.json` and `cards.json`. The id is lowercase words and dashes.
   `version` starts at `1.0.0`. `authors`: whoever the teacher says.
3. **Write the cards** following AUTHORING.md. Write every card from scratch.
   Check facts that change over time (ATT&CK, OS and tool versions) against the real source.
4. **Add framework IDs** that the cards really teach: ATT&CK where it fits, and the task numbers from
   `frameworks/cte-110901-tasks.csv` (`cte:502`).
5. **Run the checks** and fix everything they report:
   ```
   pip install -r tools/requirements.txt
   python tools/validate.py --write
   python -m pytest -q tools/tests
   python tools/check_attack.py
   ```
6. **Add the pack** to the table in README.md (title, level, number of cards).
7. **Open a pull request**: one pack (or one small group of related packs) per pull request.
   In the description, list what the pack covers and paste the output of the three checks.

## Making a PCAP exercise

A PCAP exercise is a pack of type `pcap`. ForgeRange makes a new capture for every student and every try;
you write the questions as templates. Read [PCAP-AUTHORING.md](PCAP-AUTHORING.md) and the example
`packs/pcap/pcap-arp-basics/`, then:

1. **Pick a scenario** from `schema/pcap-scenarios.json` (the kinds of traffic ForgeRange can make).
   If the traffic the teacher wants isn't there, stop and tell the teacher: a new scenario is ForgeRange code,
   not something you can add here. Don't fake it with a flash card pack.
2. **Make the folder** `packs/pcap/<id>/` with `pack.json` (`"type": "pcap"`) and `exercise.json`.
3. **Set options**: turn on the options whose facts you need (`"spoof": true`); use `{"min": a, "max": b}`
   for numbers so every try looks different.
4. **Write the questions**: `answer` is a fact NAME from that scenario. The `ask` must point at exactly one thing
   in the capture, using other facts (`{target_ip}`), and must never show the answer. Every question gets
   an `explain`; most get a `hint` that says where to look or what to filter.
5. **Run the checks** (below) and `python tools/validate.py --show <id>`. Read every question as a student would.
6. **Add the pack** to the "Packet capture exercises" table in README.md.

## Changing an existing pack

- **Never change an `id`**, of a pack, a card or a question. Student progress is stored under it.
- Fix wording freely. Add new cards with new ids.
- Bump `version`: fix = `1.0.1`, new cards = `1.1.0`, rework = `2.0.0`.

## Don't

- Don't edit `catalog.json` by hand. `validate.py --write` makes it.
- Don't add SVG pictures, HTML, or links in card text.
- Don't add real names, school names, student data, passwords or real internal addresses.
- Don't change `schema/` or `tools/` unless the teacher asks: ForgeRange reads the same format.
  `schema/pcap-scenarios.json` is made by ForgeRange; never edit it.
