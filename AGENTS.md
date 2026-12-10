# Instructions for AI tools

You are helping write learning content for this repo: flash card packs, packet capture (PCAP)
exercises, network map exercises and packet builder puzzles for a high school computer networking and security class. This file is your checklist.
Read these first, in order:

1. [AUTHORING.md](AUTHORING.md): how cards are written (voice, reading level, card shape, safety, framework IDs).
2. [packs/README.md](packs/README.md): the file format and the rules that protect student progress.
   For a PCAP exercise, also [PCAP-AUTHORING.md](PCAP-AUTHORING.md). For a network map, [NETMAP-AUTHORING.md](NETMAP-AUTHORING.md).
   For a packet builder pack, [PACKET-BUILDER-AUTHORING.md](PACKET-BUILDER-AUTHORING.md).
3. [README.md](README.md): framework ID prefixes and the list of packs that exist.
4. Two finished packs, as examples of the style: `packs/flashcards/ports-and-services/` and `packs/flashcards/defend-and-detect/`.

Hands-on labs on virtual machines (a Kali box and a target) are **not** here: they belong in the
[labs](https://github.com/direwolfsecurity/labs) repo, which has its own AGENTS.md.

**Before your first commit**, run `git config user.email`. If it is a school or work address, stop and tell the
teacher: a public repo keeps it in its history forever. Suggest their GitHub "noreply" address
(GitHub Settings → Emails → "Keep my email addresses private").

## First: whose repo is this?

Ask the teacher, if you can't tell from `git remote -v`, and remember the answer:

- **Writing for Dire Wolf's library** (`direwolfsecurity/learn`): the pack ends in a pull request there.
  `publisher` is `Dire Wolf Security`, `license` is `CC-BY-SA-4.0`. `authors` stays the people who wrote it:
  the teacher (and anyone they name) keeps the credit. Publisher only says whose library it is in.
- **Writing for the teacher's own classroom** (their fork, or a local copy): nothing goes back to Dire Wolf.
  `publisher` is the teacher's school or their own name (ask which they want students to see).
  When the pack is done, they load it into their ForgeRange (see README.md, "Your own packs").

## Making a new pack

1. **Pick one topic** the teacher asked for. Check README.md's pack table so you don't repeat a pack.
   If a topic overlaps an existing pack, cover what it does not.
2. **Make the folder** `packs/flashcards/<id>/` with `pack.json` and `cards.json`. The id is lowercase words and dashes.
   `version` starts at `1.0.0`, `released` is today (YYYY-MM-DD), and `changes` has one entry for
   that version: `{"version": "1.0.0", "date": "<today>", "notes": "First release."}`.
   `publisher`: see "whose repo is this" above. `authors`: whoever the teacher says. When a teacher's own pack
   moves to Dire Wolf's library, change only `publisher`; keep `authors`.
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
you write the traffic and the questions as templates. Read [PCAP-AUTHORING.md](PCAP-AUTHORING.md) and an
example in `packs/pcap/` that is close to what the teacher wants, then:

1. **Choose the traffic.** If a built-in scenario in `schema/pcap-scenarios.json` fits (like `arp`), use
   `"scenario"` and `"options"`. Otherwise write a **recipe** (`"traffic"`): hosts, values, steps and facts,
   from the blocks listed under `recipe` in `schema/pcap-scenarios.json` (arp, ping, traceroute, udp, tcp,
   http, dns, dhcp, tls, noise). Any text protocol (FTP, Telnet, SMTP ...) is a `tcp` or `udp` step with
   your own `data` and `marks` that name its Wireshark fields. Don't fake traffic with a flash card pack.
   Only if no block can make it, stop and tell the teacher what is missing.
2. **Make the folder** `packs/pcap/<id>/` with `pack.json` (`"type": "pcap"`) and `exercise.json`.
3. **Make every try different**: random values (`pick`, `words`, `number`), no fixed addresses, a `noise`
   step, ranges for counts. Every fact must exist in every try.
4. **Write the questions**: `answer` is a fact NAME. The `ask` must point at exactly one thing in the capture,
   using other facts (`{site}`), and must never show the answer. Every question gets an `explain`; most get
   a `hint` that says where to look or what to filter.
5. **Run the checks** (below), then `python tools/validate.py --show <id> --seed N` for a few seeds. That is a
   real try made by ForgeRange's own engine (`tools/pcapkit/`). Read every question as a student would,
   in every seed. Fix anything that could mean two things.
6. **Add the pack** to the "Packet capture exercises" table in README.md.

## Making a network map exercise

A network map is a pack of type `netmap` (`packs/netmap/<id>/pack.json` and `map.json`). Read
[NETMAP-AUTHORING.md](NETMAP-AUTHORING.md) and the example closest to what the teacher wants
(`netmap-home-network`, `netmap-team-network` to read; `netmap-build-dmz` to build), then:

1. **Pick the mode.** `read` for questions about a map (gateway, mask, network and broadcast addresses,
   DNS, zones, which device has an address). `build` for dragging parts into zones and cabling them.
2. **Keep it classroom sized**: an edge, a firewall, a DMZ, team or home networks. No campus, MAN or WAN.
   Inside networks use private addresses; anything "on the Internet" uses 198.51.100.0/24, 203.0.113.0/24
   or 192.0.2.0/24. Never real addresses of a school, company or home.
3. **Read maps: make every try different.** Put `values` in network `cidr`s (`192.168.{team}.0/{size}`),
   use `{"min": a, "max": b}` hosts, mark the student's device `"you": true`.
   Then `python tools/validate.py --facts <id>` lists every fact you can ask about.
4. **Write the questions** (read) or **goals** (build). An `answer` is a fact NAME (`you.gateway`); a
   `device` fact is answered by clicking the map. A build map needs a `solution` that meets every goal.
5. **Run the checks** (below), then `python tools/validate.py --show <id> --seed N` for a few seeds and read
   every question as a student would. The engine is ForgeRange's own (`tools/netmapkit/`).
6. **Add the pack** to the "Network maps" table in README.md.

## Making a packet builder pack

A packet builder pack is a pack of type `packets`. Each puzzle shows a packet and the student builds the reply.
ForgeRange rolls new hosts and values for every try; you write the packets as templates. Read
[PACKET-BUILDER-AUTHORING.md](PACKET-BUILDER-AUTHORING.md) and the example in `packs/packets/` closest to what
the teacher wants, then:

1. **Pick what the student practices**: one idea per puzzle (swap the addresses, seq + 1, which ICMP type,
   which layers). Layers, fields and choices are in `schema/packet-builder.json`; you can't add new ones.
2. **Make the folder** `packs/packets/<id>/` with `pack.json` (`"type": "packets"`) and `builder.json`.
3. **Write hosts and values**, never fixed addresses: hosts get new IPs and MACs every try, values
   (`number`, `pick`) new numbers. Use `from`/`to` on packets so MACs, IPs and TTL fill themselves in.
4. **Write the puzzles**: `given` (the packet(s) the student sees), `reply` (the right answer, as templates
   like `{cseq+1}`), `show` for fields you fill in for them, `any` where any value is right, `why` per field,
   `decoys` for the value tray (the classic mistakes: `{cseq}` next to `{cseq+1}`, 128 next to 64).
5. **Run the checks** (below), then `python tools/validate.py --show <id> --seed N` for a few seeds and read
   every puzzle as a student would. Every answer must be something the student can work out from the
   given packet, the ask, or the tray.
6. **Add the pack** to the "Packet builder" table in README.md.

## Changing an existing pack

- **Never change an `id`**, of a pack, a card, a question or a puzzle. Student progress is stored under it.
- Fix wording freely. Add new cards with new ids.
- Bump `version`: fix = `1.0.1`, new cards = `1.1.0`, rework = `2.0.0`.
- Set `released` to today and add an entry **at the top** of `changes` for the new version, with one or two
  plain sentences on what changed. Teachers read it before they update. Never edit or remove old entries.
- Keep `publisher`, and add yourself to `authors` if you wrote part of it. Keep the license of a pack you changed.

## When ForgeRange can't do it yet

If the content needs something the format doesn't have (a new question kind, a new pack type, a new recipe
block), **stop. Don't change ForgeRange or `tools/` from here, and don't write content that only works with a
change that isn't merged.**

1. Open an issue in [direwolfsecurity/forgerange](https://github.com/direwolfsecurity/forgerange/issues) titled
   "Content request: ...". Say what the content needs, a small example of the JSON you'd like to write, and why
   the existing pieces don't work.
2. Tell the teacher what you asked for, and offer a version that works today, if there is one.
3. When ForgeRange has it, the checks here pass and you can finish.

## Don't

- Don't edit `catalog.json` by hand. `validate.py --write` makes it.
- Don't add SVG pictures, HTML, or links in card text.
- Don't add real names, school names, student data, passwords or real internal addresses. That includes
  sample passwords and examples.
- Don't merge your own pull request. A person merges after the checks pass.
- Don't change `schema/` or `tools/` unless the teacher asks: ForgeRange reads the same format.
  `schema/pcap-scenarios.json`, `tools/pcapkit/` and `tools/netmapkit/` are made by ForgeRange; never edit them.
