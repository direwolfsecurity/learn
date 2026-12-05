# learn

Learning activities for [ForgeRange](https://github.com/direwolfsecurity/forgerange):
flash cards and packet capture (PCAP) exercises, later quizzes and a packet builder. This repo holds the **content only**.
ForgeRange holds the players that show it.

In ForgeRange, students see **Learn / Practice / Compete**:

- **Learn**: activities in the browser, from this repo.
- **Practice**: hands-on labs on range VMs, from [labs](https://github.com/direwolfsecurity/labs).
- **Compete**: events and teams.

## Packs

### Flash cards

| Pack | Level | Cards |
|---|---|---|
| [The ATT&CK tactics](packs/flashcards/attack-tactics/) | intro | 20 |
| [Defend and detect](packs/flashcards/defend-and-detect/) | core | 22 |
| [IP addressing and subnetting](packs/flashcards/ip-addressing/) | core | 34 |
| [Linux command line basics](packs/flashcards/linux-command-line/) | intro | 39 |
| [Linux folders](packs/flashcards/linux-folders/) | intro | 27 |
| [Linux for defenders](packs/flashcards/linux-for-defenders/) | core | 23 |
| [OSI and TCP/IP layers](packs/flashcards/osi-and-tcp-ip/) | intro | 33 |
| [Ports and services](packs/flashcards/ports-and-services/) | intro | 27 |
| [Recon and scanning](packs/flashcards/recon-and-scanning/) | core | 27 |
| [Service to port](packs/flashcards/service-ports/) | intro | 24 |
| [Windows command line basics](packs/flashcards/windows-command-line/) | intro | 39 |
| [Windows folders](packs/flashcards/windows-folders/) | intro | 22 |

### Packet capture exercises

A new capture for every student and every try, so answers can't be shared or memorized.
How to write one: [PCAP-AUTHORING.md](PCAP-AUTHORING.md).

| Pack | Level | Questions |
|---|---|---|
| [Read a capture: ARP](packs/pcap/pcap-arp-basics/) | intro | 10 |
| [Read a capture: ARP spoofing](packs/pcap/pcap-arp-spoofing/) | core | 7 |
| [Read a capture: the TCP handshake](packs/pcap/pcap-tcp-handshake/) | intro | 7 |
| [Read a capture: DNS lookups](packs/pcap/pcap-dns-lookups/) | intro | 7 |
| [Read a capture: a password over plain HTTP](packs/pcap/pcap-http-cleartext-login/) | intro | 8 |
| [Read a capture: an FTP login](packs/pcap/pcap-ftp-login/) | intro | 6 |
| [Read a capture: ping and traceroute](packs/pcap/pcap-ping-traceroute/) | intro | 8 |
| [Read a capture: DHCP](packs/pcap/pcap-dhcp/) | intro | 8 |
| [Read a capture: a port scan](packs/pcap/pcap-port-scan/) | core | 5 |

### Network maps

Read a small network's map (new addresses every try) or build one by dragging parts into zones and cabling them.
How to write one: [NETMAP-AUTHORING.md](NETMAP-AUTHORING.md).

| Pack | Level | Mode | Tasks |
|---|---|---|---|
| [Read a map: a home network](packs/netmap/netmap-home-network/) | intro | read | 7 questions |
| [Read a map: your team's network](packs/netmap/netmap-team-network/) | intro | read | 9 questions |
| [Build it: small office with a DMZ](packs/netmap/netmap-build-dmz/) | intro | build | 7 goals |

### Packet builder

The student sees a packet (a SYN, a ping, an ARP request, a DNS query) and builds the reply: drag the values into
the boxes, set the flags, and for some puzzles pick the layers too. New addresses and numbers every try.
How to write one: [PACKET-BUILDER-AUTHORING.md](PACKET-BUILDER-AUTHORING.md).

| Pack | Level | Puzzles |
|---|---|---|
| [Build it: the TCP handshake](packs/packets/packets-tcp-handshake/) | intro | 3 |
| [Build it: closing and refusing TCP](packs/packets/packets-tcp-close-reset/) | core | 3 |
| [Build it: ping and ICMP](packs/packets/packets-ping-icmp/) | intro | 3 |
| [Build it: ARP replies](packs/packets/packets-arp/) | intro | 3 |
| [Build it: DNS answers](packs/packets/packets-dns/) | core | 2 |
| [Build it: any reply, layers too](packs/packets/packets-mixed-replies/) | core | 5 |

## How a teacher gets the content

A ForgeRange admin opens **Content library**, which reads this repo's `catalog.json`
from a release, and picks the packs to load. Content is for the whole server.

No internet on the range? Download a release's `.zip` from the Releases page
(or **Code → Download ZIP**), carry it over, and upload it in the Content library.

**Releases** are git tags (`v0.1.0`, `v0.2.0`, ...). ForgeRange shows when a loaded pack
has a newer version, with its change notes, and updates it only when the teacher says so.

Every pack says who put it out and when, like any published content: `publisher`, `authors`,
`version`, `released`, `license` and `changes` (what changed in each version). See [packs/README.md](packs/README.md).

## Your own packs

Teachers can write their own packs (by hand, or with an AI tool: point it at [AGENTS.md](AGENTS.md)) and
use them in their own ForgeRange. Two ways, pick one:

**Keep them for your classroom.** Nothing comes back to Dire Wolf.

1. **Fork** this repo on GitHub (it must stay public: ForgeRange downloads it without a login).
   Or just download it and work in a folder on your computer.
2. Write packs in your copy. Set `publisher` to your school or your name, and map packs to **your own**
   task list in `frameworks/` with your own key (the `cte:` list is Pennsylvania's). Run the checks in [AGENTS.md](AGENTS.md).
3. Load them into your ForgeRange, either way:
   - **From your fork:** in the Content library, pick **Add a repo…** in the repo list and paste
     `yourname/learn` (or its GitHub link). The library then lists your fork's releases (tags), `main`, and its
     other branches, so you can try new packs from a branch before you merge them. Dire Wolf's repo stays in
     the list, so you keep getting our packs from us. A pack id already loaded from one repo can't be replaced
     from another, so your fork's copies of our packs show as "From another repo": load only your own.
     (Needs ForgeRange with repo sources; on an older one, set `FORGERANGE_LEARN_REPO=yourname/learn` in
     `/opt/forgerange/.env` and restart instead.)
   - **As a zip:** zip your repo folder (it must contain `packs/`) and use **Upload a release zip** in the Content library.
     Works with no internet and no GitHub account.
4. Bump `version` and add to `changes` whenever you change a pack, so ForgeRange offers the update.

**Share them with everyone.** Open a pull request here (see [AGENTS.md](AGENTS.md)): one pack, CC BY-SA 4.0,
`publisher` `Dire Wolf Security`, and you stay in `authors` (you keep the credit). Once it is in a release, every ForgeRange can load it.

Pack ids must be unique on a server: give your packs new ids, and don't reuse one of ours for a different pack.

**Work on Dire Wolf's library directly.** Dire Wolf can add trusted authors as collaborators on this repo. They push
branches here (no fork needed), every school sees those branches in the Content library, and `main` only changes
through a reviewed pull request.

## Layout

| Path | What |
|---|---|
| `catalog.json` | Every pack, made by `tools/validate.py --write`. Don't edit by hand. |
| `packs/<type>/<id>/` | One pack, in the folder for its kind (`flashcards`, `pcap`, `netmap`, `packets`). See [packs/README.md](packs/README.md) to write one. |
| `schema/` | JSON Schemas: `pack`, `flashcards`, `pcap-exercise`, `netmap`, `packet-builder`, `catalog`; `pcap-scenarios.json` and `packet-builder.json` (made by ForgeRange: the built-in scenarios and every recipe block; the packet builder's layers, fields and choices). |
| `tools/` | The checkers and their tests. CI runs `validate.py` on every pull request; run `check_attack.py` yourself. `tools/pcapkit/`, `tools/netmapkit/` and `tools/packetkit/` are copies of ForgeRange's capture, network map and packet builder engines (don't edit them here). |
| `frameworks/` | Task lists (CSV) for your own frameworks, like `cte:`. |
| `AUTHORING.md` | How cards are written: voice, reading level, card shape, safety, framework IDs. |
| `PCAP-AUTHORING.md` | How PCAP exercises are written: scenarios, facts, question templates, hints, explanations. |
| `NETMAP-AUTHORING.md` | How network map exercises are written: the grid, zones, addresses per try, facts, questions, build goals. |
| `PACKET-BUILDER-AUTHORING.md` | How packet builder puzzles are written: hosts, values, given packets, the reply, the tray. |
| `AGENTS.md` | Step-by-step for an AI tool writing a pack. |

## Framework IDs

Each pack, and each card if you like, can list the framework items it teaches.
ForgeRange uses these for reports ("which ATT&CK techniques has this class practiced?").
Write them as `framework:ID`, using MITRE's own ID:

| Prefix | Framework | Examples |
|---|---|---|
| `attack:` | ATT&CK (Enterprise, Mobile, ICS) | `attack:T1046`, `attack:T1059.001`, `attack:TA0007` (tactic), `attack:M1031` (mitigation), `attack:DS0029`, `attack:DET0001` (detection) |
| `d3fend:` | D3FEND | `d3fend:D3-NTA` |
| `car:` | Cyber Analytics Repository | `car:CAR-2013-05-004` |
| `engage:` | Engage | `engage:EAC0001` |
| `atlas:` | ATLAS (AI systems) | `atlas:AML.T0043`, `atlas:AML.TA0002` |
| `capec:` | CAPEC | `capec:CAPEC-66` |
| `cwe:` | CWE | `cwe:CWE-79` |

**Your own frameworks.** Any other short lowercase key works too, for a framework you load into
ForgeRange yourself from a CSV (**Frameworks → Add a framework**): a state task list, a course outline,
certification objectives. A card can list MITRE IDs and your own side by side.

| Prefix | Framework | Examples |
|---|---|---|
| `cte:` | The Pennsylvania CTE competency task list for Computer Systems Networking and Telecommunications (CIP 11.0901), by task number. The list: [frameworks/](frameworks/) | `cte:502` (common TCP and UDP ports), `cte:1006` (common security threats) |

To report on `cte:` IDs, load [frameworks/cte-110901-tasks.csv](frameworks/cte-110901-tasks.csv) into ForgeRange with the key `cte`.
If your program uses a different list, give it its own key.

The checker tests the format. ForgeRange checks each ID against the catalogs it has loaded
and flags any it does not know.

## Check your work

```
pip install -r tools/requirements.txt
python -m pytest -q tools/tests
python tools/validate.py
python tools/check_attack.py     # are the ATT&CK IDs still current? (needs internet)
```

## Write a pack

Start with [AUTHORING.md](AUTHORING.md). Using an AI tool? Point it at this repo and tell it to follow
[AGENTS.md](AGENTS.md).

## License

- **Content** (packs, cards, pictures, docs): [CC BY-SA 4.0](LICENSE).
- **Code** (tools, schemas): [GPL-3.0](LICENSE-CODE).

Use it in your class, change it, share it, even in something you sell. Two conditions: credit "Dire Wolf Security / Tim Rosenberg",
and release your changed version under the same license so it stays free for the next person.

MITRE ATT&CK, D3FEND, CAR, Engage, ATLAS, CAPEC and CWE are MITRE's. This repo uses only their IDs.

## About Dire Wolf Security

Dire Wolf Security is a **fictional company**, made up for teaching. It is not a registered business.
It sells nothing, offers no services and is not tied to any school, employer or real company.
Any resemblance to a real organization is a coincidence.

The content is real, though: written by Tim Rosenberg, free to use, copy and change.

Views are my own (Tim Rosenberg), not those of any school, employer or other organization.
