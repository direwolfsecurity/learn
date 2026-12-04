# Writing PCAP exercises

A PCAP exercise gives each student a packet capture to open in Wireshark, then asks questions about it.
ForgeRange **makes a new capture for every student and every try**. Addresses, MAC addresses, makers,
noise and frame order all change. So answers can't be shared, and a student who tries again can't
just type in last time's answers.

You don't write the capture and you don't write the answers. You write:

1. which **scenario** to use (the kind of traffic, like `arp`) and its **options** (how much noise, an attack or not),
2. **questions** as templates, where `{target_ip}` is filled in from the student's own capture,
3. for each question, which **fact** is the answer, a **hint**, and an **explanation**.

ForgeRange works out each student's answer from their own capture.

The rest of the voice and reading level rules are the same as for flash cards: read [AUTHORING.md](AUTHORING.md) first.

## What the student sees

- A **Download your capture** button and your `intro` text.
- Your questions, filled in from their capture. A fact with a fixed list of values (like `target_vendor`)
  is shown as buttons to pick from. Everything else is typed in. ForgeRange is forgiving about format:
  `00-50-56-AB-CD-EF` and `00:50:56:ab:cd:ef` are the same MAC, and an answer in the wrong shape
  ("banana" for a MAC) does not use up a try.
- **Two tries** per question, and a **hint** button if you wrote one.
  Right the first time without the hint = full points. After the hint, or on the second try = half.
- When a question closes (right, or out of tries), they see the answer, your `explain` text, and **where it is**:
  the frame number, the Wireshark field name, a display filter to paste, and the frame's bytes
  with the answer's bytes marked.
- When every question is closed: their score, the whole packet list, and **Try again with a new capture**.

## The files

```
packs/pcap/pcap-arp-basics/
  pack.json       "type": "pcap" (everything else as for flash cards)
  exercise.json   scenario, options, intro, questions
```

`exercise.json`:

```json
{
  "scenario": "arp",
  "options": { "noise_pairs": { "min": 2, "max": 5 }, "unanswered": true },
  "intro": "Download your capture and open it in Wireshark. ...",
  "questions": [
    {
      "id": "who-answered",
      "ask": "Which MAC address answered the request for {target_ip}?",
      "answer": "target_mac",
      "hint": "Replies have opcode 2. Try the filter arp.opcode == 2.",
      "explain": "Frame {reply_frame} is the reply: {target_ip} is at {target_mac}. The answer is the Sender MAC address in the ARP part of the reply.",
      "points": 2,
      "frameworks": ["cte:503"]
    }
  ]
}
```

| Field | What | Rules |
|---|---|---|
| `scenario` | The kind of traffic. | A key from `schema/pcap-scenarios.json`. |
| `options` | The scenario's settings. | A number, or `{"min": a, "max": b}` for a new random number every try. true or false for on/off options. Left out = the default. |
| `intro` | Shown above the download button. | Plain text, up to 1000 characters. Say what the capture is. |
| `id` | The question's name. | Lowercase words and dashes. **Never change it** after release: student answers are kept under it. |
| `ask` | The question. | 5 to 400 characters. May use `{fact}` names, **never the answer's own fact**. |
| `answer` | The **name** of the fact that is the answer. | Like `target_mac`. Never a value. |
| `hint` | A nudge. Costs half the points. | Optional. Never the answer: it can't use the answer's fact. |
| `explain` | Why that is the answer. | Required. May use any fact, the answer too. |
| `points` | 1 to 5. | Default 1. Use 2 for questions that take real digging. |
| `frameworks` | What the question teaches. | Same IDs as flash cards (`attack:T1557.002`, `cte:902`). |

## Scenarios and facts

A **scenario** is code in ForgeRange that builds one kind of traffic. Each scenario lists:

- its **options**, with their limits,
- its **facts**: every value a question can ask about or show. Each fact has a kind
  (`mac`, `ip`, `number`, `text`), an example value, and, if it can be pointed at, where it is in the capture.

The full list is [`schema/pcap-scenarios.json`](schema/pcap-scenarios.json). **That file is the truth**:
ForgeRange makes it, and the checker uses it. Don't edit it by hand.

Some facts only exist when an option is on. They say `"needs": "spoof"`. To use one, set
`"spoof": true` in `options` (a range or a default won't do).

### The `arp` scenario (version 1)

One small office network. The **asker** asks "Who has `{target_ip}`?" and the **target** replies.
Nothing else ever asks for the target, so "the request for `{target_ip}`" always means one frame.

| Option | Default | What it adds |
|---|---|---|
| `noise_pairs` (0 to 12) | 3 | Other request and reply pairs between other hosts and the gateway. |
| `unanswered` | false | A host asks 2 to 4 times for an address nobody has. |
| `gratuitous` | false | A new host announces its own address (Wireshark: "ARP Announcement"). |
| `spoof` | false | ARP spoofing: the asker gets the real gateway's MAC, then an attacker keeps sending replies nobody asked for, saying the gateway's IP is at the attacker's MAC. |

Facts (see the JSON for every description and example):

| Facts | Needs |
|---|---|
| `asker_ip`, `asker_mac`, `target_ip`, `target_mac`, `target_vendor` (pick from Apple, Dell, Google, Raspberry Pi, VMware) | |
| `request_frame`, `reply_frame`, `request_eth_dst` (broadcast), `request_target_mac` (all zeros), `reply_eth_dst` (the asker's MAC), `request_opcode` (1), `reply_opcode` (2) | |
| `frame_count`, `request_count`, `reply_count`, `broadcast_count`, `network` (these point at no one frame) | |
| `unanswered_ip`, `unanswered_asker_ip`, `unanswered_tries` | `unanswered` |
| `gratuitous_ip`, `gratuitous_mac`, `gratuitous_frame` | `gratuitous` |
| `gateway_ip`, `gateway_mac`, `attacker_mac`, `attacker_ip`, `victim_ip`, `victim_mac`, `spoof_frame`, `spoof_count` | `spoof` |

### Need traffic that isn't here?

TCP handshakes, UDP, DNS, ICMP and HTTP are planned. A new scenario (or a new fact for an old one) is
code in ForgeRange, not in this repo, so nothing from a content pack ever runs on a server.
Ask for it in an issue on this repo: say what traffic, and what you want students to find in it.
Once ForgeRange has it, its facts show up in `schema/pcap-scenarios.json`.

## Writing good questions

- **The `ask` has to point at one thing.** Students can't see your template, only their capture.
  "Which MAC address answered?" is unclear when there are six replies. "Which MAC address answered the
  request for `{target_ip}`?" is not. Use one fact to point at another.
- **Never show the answer.** The checker refuses `{target_mac}` in the `ask` or `hint` of a question
  whose answer is `target_mac`. ForgeRange also makes sample captures and refuses a question whose
  `ask` or `hint` can show the answer's value through another fact (the asker's MAC is also the reply's
  destination, for example).
- **One answer per question, and no two questions with the same answer.** Once a question closes, it shows its answer.
- **Hints say where to look or what to filter**, not what to find:
  "Replies have opcode 2. Try the filter arp.opcode == 2."
- **`explain` teaches.** Say why that is the answer, and how to find it next time. ForgeRange already shows
  the frame, field, filter and bytes, so you don't need to repeat those.
- **Build up.** Start with counting and reading one field, then following a conversation, then spotting what's wrong.
  8 to 12 questions is a good size.
- **Attack exercises teach defense too.** Say in an `explain` how defenders spot it and stop it.
  The intro of any exercise about attacks says to watch only networks you have permission to watch.
- **Keep the words plain**, like the flash cards: short sentences, one idea each, explain new terms.

## Check your exercise

```
pip install -r tools/requirements.txt
python tools/validate.py --write              # format, scenarios, facts, options, catalog
python tools/validate.py --show <pack-id>     # read the questions with example values filled in
python -m pytest -q tools/tests
python tools/check_attack.py                  # if you used attack: IDs
```

Read the `--show` output out loud, like a student would. If a question could mean two things, rewrite it.

Have a ForgeRange checkout? Make a real capture with its answers (a different one for each seed):

```
python scripts/pcap_exercise.py try ../learn/packs/pcap/<pack-id> --seed 7 --out /tmp/try.pcap
```

Or load the pack from `main` in ForgeRange's Content library and play it as a student.

## Changing an exercise

- **Never change an `id`** (pack or question).
- Bump `version` for every change (fix `1.0.1`, new questions `1.1.0`, rework `2.0.0`).
- When a teacher loads a new version, students with a try still open are asked to start a new one,
  because the questions may have changed. Finished tries and their scores stay.
