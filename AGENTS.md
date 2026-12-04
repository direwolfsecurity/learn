# Instructions for AI tools

You are helping write learning content for this repo: flash card packs and packet capture (PCAP)
exercises for a high school computer networking and security class. This file is your checklist.
Read these first, in order:

1. [AUTHORING.md](AUTHORING.md): how cards are written (voice, reading level, card shape, safety, framework IDs).
2. [packs/README.md](packs/README.md): the file format and the rules that protect student progress.
   For a PCAP exercise, also [PCAP-AUTHORING.md](PCAP-AUTHORING.md).
3. [README.md](README.md): framework ID prefixes and the list of packs that exist.
4. Two finished packs, as examples of the style: `packs/flashcards/ports-and-services/` and `packs/flashcards/defend-and-detect/`.

## First: whose repo is this?

Ask the teacher, if you can't tell from `git remote -v`, and remember the answer:

- **Writing for Dire Wolf's library** (`direwolfsecurity/learn`): the pack ends in a pull request there.
  `publisher` is `Dire Wolf Security`, `license` is `CC-BY-SA-4.0`.
- **Writing for the teacher's own classroom** (their fork, or a local copy): nothing goes back to Dire Wolf.
  `publisher` is the teacher's school or their own name (ask which they want students to see).
  When the pack is done, they load it into their ForgeRange (see README.md, "Your own packs").

## Making a new pack

1. **Pick one topic** the teacher asked for. Check README.md's pack table so you don't repeat a pack.
   If a topic overlaps an existing pack, cover what it does not.
2. **Make the folder** `packs/flashcards/<id>/` with `pack.json` and `cards.json`. The id is lowercase words and dashes.
   `version` starts at `1.0.0`, `released` is today (YYYY-MM-DD), and `changes` has one entry for
   that version: `{"version": "1.0.0", "date": "<today>", "notes": "First release."}`.
   `publisher`: see "whose repo is this" above. `authors`: whoever the teacher says.
   `license`: `CC-BY-SA-4.0` unless the teacher picks another (a pack changed from one of ours must stay `CC-BY-SA-4.0`).
3. **Write the cards** following AUTHORING.md. Write every card from scratch.
   Check facts that change over time (ATT&CK, OS and tool versions) against the real source.
4. **Add framework IDs** that the cards really teach: ATT&CK where it fits, plus the teacher's own task list.
   `cte:` (`frameworks/cte-110901-tasks.csv`) is Pennsylvania's CTE list, used by Dire Wolf's packs.
   A teacher elsewhere uses **their own** list: ask for it, add it as a CSV in `frameworks/` with a short key
   of their choice (`txcs:`, `nicenet:`), and use that key. Never put `cte:` IDs on a pack unless the teacher teaches that list.
5. **Run the checks** and fix everything they report:
   ```
   pip install -r tools/requirements.txt
   python tools/validate.py --write
   python -m pytest -q tools/tests
   python tools/check_attack.py
   ```
6. **Add the pack** to the table in README.md (title, level, number of cards).
7. **Hand it over:**
   - Dire Wolf's library: **open a pull request**, one pack (or one small group of related packs) per pull request.
     In the description, list what the pack covers and paste the output of the three checks.
   - The teacher's own copy: commit it (and push, if it is a fork), then tell the teacher how to load it:
     **Content library**: pick their fork's `main` and **Check this release**, or zip the repo folder and use **Upload a release zip**.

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
- Set `released` to today and add an entry **at the top** of `changes` for the new version, with one or two
  plain sentences on what changed. Teachers read it before they update. Never edit or remove old entries.
- Keep `publisher`, and add yourself to `authors` if you wrote part of it. Keep the license of a pack you changed.

## Don't

- Don't edit `catalog.json` by hand. `validate.py --write` makes it.
- Don't add SVG pictures, HTML, or links in card text.
- Don't add real names, school names, student data, passwords or real internal addresses.
- Don't change `schema/` or `tools/` unless the teacher asks: ForgeRange reads the same format.
  `schema/pcap-scenarios.json` is made by ForgeRange; never edit it.
