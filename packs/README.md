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
```

A new kind of activity gets its own type folder once ForgeRange can play it.

A PCAP exercise is written differently: see [PCAP-AUTHORING.md](../PCAP-AUTHORING.md).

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
     "level": "intro",
     "minutes": 10,
     "frameworks": ["attack:T1046"],
     "tags": ["networking"],
     "authors": ["Tim Rosenberg"]
   }
   ```

3. Write `cards.json`:

   ```json
   {
     "cards": [
       { "id": "ssh", "front": "Port 22/tcp", "back": "SSH", "hint": "Secure remote shell" }
     ]
   }
   ```

4. Run `python tools/validate.py --write`. It checks the pack and adds it to `catalog.json`.
5. Open a pull request.

## Rules

- **Never change an `id`** (pack, card or question). Student progress is kept under it.
  Fix a card's words freely; give a new card a new id.
- **Bump `version`** whenever you change a pack, so teachers see an update.
  Fixes: 1.0.0 → 1.0.1. New cards: 1.0.0 → 1.1.0. A rework: 2.0.0.
- **Plain text only.** No HTML. Line breaks are fine.
- **Pictures** need `image_alt`, a short description for screen readers.
  Use your own pictures or ones you are allowed to share under CC BY-SA.
- **No real names**, no school names, no student data, no passwords.
