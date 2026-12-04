# Writing flash cards

How the packs in this repo are written. Follow it so every pack sounds like one teacher wrote it.
The format rules are in [packs/README.md](packs/README.md); this page is about the **words**.

## Who reads these cards

High school students in a computer networking and security class.
Some read below grade level. Some are learning English (Spanish, Russian, Ukrainian are common first languages).
So:

- **Short, plain sentences.** One idea per sentence. Aim for words a 7th grader knows, plus the tech term being taught.
- **Explain every new term** the first time a card uses it, or don't use it.
- **No jokes that need culture to get, no idioms** ("ballpark", "low-hanging fruit").
- **American English.**

## The shape of a card

| Part | What goes in it | Length |
|---|---|---|
| `front` | The term, command, port, or a short question. | A few words. One line if you can. |
| `back` | **First line: the answer itself.** Then a blank line, then one or two plain sentences on what it does or **why it matters** to an attacker or a defender. | Under about 300 characters. |
| `hint` | A nudge, not the answer. Often a nickname or a picture in words. | 2 to 6 words. |

The first line of the back is what the student checks their answer against, so keep it short.
The sentences after it are the teaching.

**Good**

```json
{
  "id": "rdp",
  "front": "Port 3389/tcp",
  "back": "RDP (Remote Desktop Protocol)\n\nThe full Windows desktop over the network. A favorite way in for ransomware gangs when it faces the internet.",
  "hint": "Windows remote desktop",
  "frameworks": ["attack:T1021.001", "cte:502"]
}
```

**Not like this**

```json
{
  "id": "card17",
  "front": "What is the default port number that is used by the Remote Desktop Protocol service on Microsoft Windows operating systems?",
  "back": "3389. RDP leverages TCP to facilitate GUI-based remote administration and is frequently targeted by threat actors for initial access via credential stuffing.",
  "hint": "It's 3389"
}
```

Why not: the front is a paragraph, the back uses words students don't know ("leverages", "facilitate",
"credential stuffing") without explaining them, the hint gives the answer away, the id says nothing,
and there are no framework IDs.

### Card types that work

- **Term → meaning**: `Port 22/tcp` → `SSH ...`
- **Command → what it does**, with its common switches on the front: `ipconfig /all`, `nmap -sS`, `ls -la`
- **Question → answer**: `How many usable hosts in a /26?` → `62` then the working
- **Attack → Stop: and Spot:** for defense: back is `Stop: ...` then a blank line, then `Spot: ...`
- **Concept check**: `TCP or UDP: which one checks that data arrived?`

Show the working on math cards (subnetting): the answer on line one, the steps under it.

### Reverse packs

If students should learn both directions (port → service and service → port), make a **second, smaller pack**
(see `ports-and-services` and `service-ports`). Don't put both directions in one pack.

## A pack

- **One topic**, 15 to 40 cards. Over 40, split it.
- `level`: `intro` (first weeks, no background needed), `core` (needs an intro pack first), `advanced`.
- `minutes`: about how long one pass takes. Roughly 30 seconds a card.
- `summary`: one or two sentences a teacher reads to decide whether to load it.
- Card `id`s are short words that say what the card is (`ipconfig-all`, `hosts-26`), never `card1`.

## Safety and ethics

- Any pack that teaches attack tools or scanning **starts with a permission card**
  ("Before you scan any network, what do you need?" → "Permission, in writing ...").
- Pair attacks with defense where you can. Every attack in `defend-and-detect` says how to stop it and how to spot it.
- Never teach how to hurt real people or real systems outside a lab.
- **No real names, school names, student data, real passwords or real internal IP plans.**
  Use example addresses (`192.168.1.10`, `10.0.0.5`, `2001:db8::/32`) and example names (`alice`, `YourName`).
  A password in a command? Make the command ask for it (`net user alice * /add`).
- Don't write `<name>` style placeholders: the checker refuses anything that looks like an HTML tag. Write `YourName`.

## Getting facts right

- **Write it yourself.** Don't copy text from textbooks, vendor docs, quiz sites or other card decks.
  The content is CC BY-SA, so it has to be ours to share.
- **Check anything that changes over time** against the source before you write it:
  ATT&CK tactics and IDs (ATT&CK has had **15** Enterprise tactics since v19 in 2026, when Defense Evasion
  became Stealth and Defense Impairment), OS defaults, tool options.
- When two good sources disagree (where ARP sits, for example), say so plainly on the card.

## Framework IDs

Each pack, and each card, can list what it teaches. ForgeRange uses these for class reports.
See the README for the prefixes.

- **Pack level**: the main things the whole pack teaches (a few IDs).
- **Card level**: the specific item that card teaches. It's fine for a card to have none.
- **Only map what the card really teaches.** A card about `whoami` maps to `attack:T1033`
  (System Owner/User Discovery); it does not map to every Discovery technique.
- Mitigations (`attack:M...`) go on defense cards. Tactics (`attack:TA...`) go on cards about the tactic itself.
- **ATT&CK IDs must be current.** Run `python tools/check_attack.py`. It flags IDs MITRE doesn't have
  and IDs MITRE retired, with the replacement.
- **`cte:` IDs** are task numbers from the CTE task list in
  [frameworks/cte-110901-tasks.csv](frameworks/cte-110901-tasks.csv). Map a card to the task it really helps with
  (`cte:502` for ports, `cte:801` for OSI). Use task numbers only, never section numbers like `cte:500`.

## Before you open a pull request

1. `python tools/validate.py --write` (format, pictures, catalog)
2. `python -m pytest -q tools/tests`
3. `python tools/check_attack.py` (needs internet, about 60 MB)
4. Read every card once out loud. If you stumble, rewrite it.
5. Add the pack to the table in README.md.
