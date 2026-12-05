# Packs

Packs are sorted by kind, the same way ForgeRange's Learn page shows them: one folder per
pack **type** (`flashcards`, `pcap`, ...), and inside it one folder per pack. The pack folder's
name is the pack's `id`, and its type folder must match `"type"` in `pack.json`. Pack ids are
unique across every type (ForgeRange keeps each student's progress by id, so never rename one).

```
packs/
  flashcards/                    flash card packs
    ports-and-services/
      pack.json      what the pack is (schema/pack.schema.json)
      cards.json     the cards (schema/flashcards.schema.json)
      images/        pictures the cards use (optional: PNG, JPEG or WebP, 1 MB each at most)
  pcap/                          PCAP exercises
    pcap-arp-basics/
      pack.json      "type": "pcap"
      exercise.json  scenario, options and questions (schema/pcap-exercise.schema.json)
  netmap/                        network map exercises
    netmap-team-network/
      pack.json      "type": "netmap"
      map.json       a map to read or to build (schema/netmap.schema.json)
  packets/                       packet builder puzzles
    packets-tcp-handshake/
      pack.json      "type": "packets"
      builder.json   hosts, values and puzzles (schema/packet-builder.schema.json)
```

A new kind of activity gets its own type folder once ForgeRange can play it.

A PCAP exercise is written differently: see [PCAP-AUTHORING.md](../PCAP-AUTHORING.md).
So is a network map: see [NETMAP-AUTHORING.md](../NETMAP-AUTHORING.md).
So is a packet builder pack: see [PACKET-BUILDER-AUTHORING.md](../PACKET-BUILDER-AUTHORING.md).

## Add a flash card pack

1. Make a folder in `packs/flashcards/` with a new id: lowercase words and dashes, like `ports-and-services`.
2. Write `pack.json`:

   ```json
   {
     "schema": 1,
     "id": "ports-and-services",
     "type": "flashcards",
     "title": "Ports and services",
     "summary": "Match common ports to the services that use them.",
     "version": "1.0.0",
     "released": "2026-12-04",
     "level": "intro",
     "minutes": 10,
     "frameworks": ["attack:T1046"],
     "tags": ["networking"],
     "publisher": "Dire Wolf Security",
     "authors": ["Tim Rosenberg"],
     "license": "CC-BY-SA-4.0",
     "changes": [
       { "version": "1.0.0", "date": "2026-12-04", "notes": "First release." }
     ]
   }
   ```

   Who wrote it and when, like any published content:

   | Field | What |
   |---|---|
   | `publisher` | Who puts the pack out. Students see it as the credit line: `Dire Wolf Security` here, your school or your own name in your copy. |
   | `authors` | The people who wrote it. |
   | `version`, `released` | This version and the day it came out (YYYY-MM-DD). |
   | `changes` | Every version, **newest first**: `version`, `date`, `notes` (one or two sentences). The first entry is this version. Teachers see it before they update. |
   | `license` | `CC-BY-SA-4.0` (the default and this repo's license), `CC-BY-4.0`, `CC-BY-NC-SA-4.0` or `CC0-1.0`. A pack changed from one of ours stays `CC-BY-SA-4.0`. |

3. Write `cards.json`:

   ```json
   {
     "cards": [
       { "id": "ssh", "front": "Port 22/tcp", "back": "SSH", "hint": "Secure remote shell" }
     ]
   }
   ```

4. Run `python tools/validate.py --write`. It checks the pack and adds it to `catalog.json`.
5. Dire Wolf's library: open a pull request. Your own copy: load it into your ForgeRange (see the main README, "Your own packs").

## Rules

- **Never change an `id`** (pack, card or question). Student progress is kept under it.
  Fix a card's words freely; give a new card a new id.
- **Bump `version`** whenever you change a pack, so teachers see an update.
  Fixes: 1.0.0 → 1.0.1. New cards: 1.0.0 → 1.1.0. A rework: 2.0.0.
  Set `released` to today and put a new entry at the **top** of `changes`. `validate.py` checks they agree.
- **Plain text only.** No HTML. Line breaks are fine.
- **Pictures** need `image_alt`, a short description for screen readers.
  Use your own pictures or ones you are allowed to share under CC BY-SA.
- **No real names**, no school names, no student data, no passwords.
