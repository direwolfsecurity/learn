# Writing PCAP exercises

A PCAP exercise gives each student a packet capture to open in Wireshark, then asks questions about it.
ForgeRange **makes a new capture for every student and every try**. Addresses, MAC addresses, makers,
noise and frame order all change. So answers can't be shared, and a student who tries again can't
just type in last time's answers.

You don't write the capture and you don't write the answers. You write:

1. **the traffic**, one of two ways:
   - pick a built-in **scenario** (like `arp`) and its **options**, or
   - write a **recipe** (`traffic`): the hosts, some random values, and the steps, like "look up this name,
     then log in over HTTP". Any mix of ARP, ping, traceroute, UDP, TCP, DNS, DHCP, HTTP and TLS.
     This is how you make traffic nobody has made yet, with no code. See [Recipes](#recipes-your-own-traffic).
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
  exercise.json   scenario + options (or traffic), intro, questions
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
| `scenario` | A built-in kind of traffic. | A key from `schema/pcap-scenarios.json`. Or use `traffic` instead. |
| `options` | The scenario's settings. | A number, or `{"min": a, "max": b}` for a new random number every try. true or false for on/off options. Left out = the default. |
| `traffic` | Your own traffic: a recipe. | Instead of `scenario` and `options`. See [Recipes](#recipes-your-own-traffic). |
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

Write a recipe (next section). Built-in scenarios are for traffic a recipe can't describe; ask for one
in an issue on this repo: say what traffic, and what you want students to find in it.

## Recipes: your own traffic

A recipe is the `traffic` part of `exercise.json`. It describes traffic as **data**: who is on the network,
what random values to pick, and what happens, step by step. ForgeRange runs it again for every try, with
a new network, new addresses and new values. Nothing in it is code, so it is safe to load from anyone.

The examples to copy from:

| Pack | Shows |
|---|---|
| `pcap-tcp-handshake` | One TCP connection: SYN, SYN-ACK, ACK, data, FIN. |
| `pcap-dns-lookups` | DNS queries, answers, a name that does not exist. |
| `pcap-http-cleartext-login` | An HTTP login form, a redirect, a session cookie. |
| `pcap-ftp-login` | Raw TCP with your own text (FTP commands) and `marks` for Wireshark's FTP fields. |
| `pcap-ping-traceroute` | Ping, TTL, and a traceroute to an internet host. |
| `pcap-dhcp` | Discover, Offer, Request, ACK. |
| `pcap-port-scan` | A step repeated a random number of times (`repeat`, `{n}`), counting frames. |

A small one:

```json
"traffic": {
  "hosts": {
    "pc":  { "os": "windows" },
    "web": { "os": "linux", "name": "{site}" }
  },
  "values": {
    "site": { "pick": ["intranet.northwind.example", "portal.contoso.example"] },
    "user": { "words": "usernames" },
    "pass": { "words": "passwords" }
  },
  "steps": [
    { "do": "noise", "count": [4, 8] },
    { "do": "dns",  "name": "lookup", "from": "pc", "query": "{site}" },
    { "do": "http", "name": "login",  "from": "pc", "to": "web", "method": "POST", "path": "/login",
      "headers": { "Content-Type": "application/x-www-form-urlencoded" },
      "body": "username={user}&password={pass}", "status": 302 }
  ],
  "facts": {
    "web_ip":      { "kind": "ip", "frame": "lookup.response", "field": "dns.a" },
    "password":    { "value": "{pass}", "frame": "login.request", "field": "urlencoded-form.value",
                     "filter": "http.request.method == \"POST\"" },
    "login_frame": { "frame_number": "login.request" },
    "dns_count":   { "count": { "protocol": "DNS" } }
  }
}
```

### Hosts

`"hosts"` names the computers. Every host gets a new IP and MAC address every try.

| Key | What |
|---|---|
| `os` | `windows` (TTL 128), `linux` or `macos` (TTL 64), `cisco` (TTL 255). Changes TTLs and ping data. |
| `vendor` | Who made the network card: Apple, Cisco, Dell, Google, Raspberry Pi, VMware. Left out = random. |
| `name` | Its DNS name. May use values: `"{site}"`. Needed for `{web.name}`. |
| `internet` | `true` = a server on the internet. It gets a public test address (192.0.2.x or 203.0.113.x), its frames go through the gateway, and its TTL drops on the way. |
| `hops` | Internet hosts only: how many routers are on the way (1 to 15). Left out = 5 to 11. |
| `ip`, `mac` | Fixed addresses. Leave them out: answers should change every try. |

There is always a `gateway` (a Cisco router, `.1` or `.254`). It is also the DNS and DHCP server unless
a step names another host. Use a host's parts anywhere: `{web.ip}`, `{web.mac}`, `{web.vendor}`,
`{web.name}`, `{web.os}`, `{web.ttl}`, `{web.hops}`.

### Values

`"values"` are picked again for every try. Use them as `{name}` anywhere: in other values, steps and facts.

| Value | Gives |
|---|---|
| `{"pick": ["a", "b"]}` | One of your list. |
| `{"words": "usernames"}` | One from a built-in list: `first_names`, `last_names`, `usernames`, `passwords`, `domains`, `hostnames`, `paths`, `user_agents`, `web_servers`, `words`. See `schema/pcap-scenarios.json`. |
| `{"number": [1, 9]}` | A whole number, low to high. |
| `{"text": "{user}@{site}"}` | Text made of other values. |
| `{"base64": "{user}:{pass}"}` | That text in Base64 (for HTTP Basic auth). |
| `{"hex": 8}` | That many random bytes, as hex (session IDs). |

Write `{{` and `}}` for a real brace.

### Steps

Each step has `"do"` (the block) and a `"name"`. Steps happen in order, a short random gap apart.

| Key | For every step |
|---|---|
| `name` | Lowercase, `-` and `_`. Frame labels start with it: `login.request`. |
| `gap_ms` | Wait before the step, in milliseconds, or `[low, high]`. |
| `repeat` | Do the step this many times (up to 30), or `[low, high]`. Inside it, `{n}` is 1, 2, 3 ... Labels of repeat 2 and on are `scan#2.syn`, `scan#3.syn` ... |

| Block | Keys (required in **bold**) | Frame labels |
|---|---|---|
| `arp` | **from**, **to**, answered | `request`, `reply` |
| `ping` | **from**, **to**, count (1 to 30, default 4), answered | `request1`, `reply1`, `request2` ... |
| `traceroute` | **from**, **to**, probes (1 to 3, default 3) | `probe<hop>-<n>`, `hop<hop>-<n>` (the answer to that probe: a router's Time-to-live exceeded, or the last hop's echo reply). Hop 1 is the gateway. |
| `dns` | **from**, **query**, server, answer, ttl, nxdomain | `query`, `response` |
| `dhcp` | **client**, server, lease | `discover`, `offer`, `request`, `ack` |
| `tcp` | **from**, **to**, **port**, sport, messages, protocol, open (`handshake`, `refused`, `filtered`), close (`fin`, `server-fin`, `rst`, `none`) | `syn`, `syn-ack`, `ack`, each message (its `name`, or `data1`, `data2` ...), `ack1` ... (a bare ACK after message 1), `fin`, `fin-ack`, `last-ack`, `rst`, `syn-retry` |
| `udp` | **from**, **to**, **port**, **messages**, sport, protocol | each message (its `name`, or `data1` ...) |
| `http` | **from**, **to**, port (80), method, path, host, headers, body, marks, status, reason, response_headers, response_body, response_marks, close | the TCP labels, plus `request`, `response` |
| `tls` | **from**, **to**, port (443), sni, records, close | the TCP labels, plus `client-hello`, `server-hello`, `client-finish`, `server-finish`, `data1` ... |
| `noise` | **count** (or `[low, high]`), kinds (`arp`, `dns`, `ping`) | none: other hosts chatting, spread over the whole capture |

A **message** (in `tcp` and `udp`) is `{"from": "client" or "server", "data": "text"}`, or `"hex"` instead of
`"data"` for bytes. Optional: `name` (its label), `info` (the Info column), and `marks`.
`"\r\n"` in JSON is a real line end. A message holds up to 1400 bytes.

**marks** name pieces of your text with Wireshark field names, so a fact can point at them:
`"marks": {"ftp.request.command": "PASS", "ftp.request.arg": "{pass}"}`. Each piece must be in the message.
That is how any text protocol (FTP, Telnet, SMTP, POP3, IRC, a made-up one) gets fields.
Use the field name Wireshark really uses (look it up in Wireshark: select the field, the status bar shows it),
and set `"protocol"` to what Wireshark's Protocol column would say.

The fields each block fills in on its own (like `dns.a`, `tcp.flags`, `http.authorization`) are listed
per block in `schema/pcap-scenarios.json` under `recipe`. Each one has been checked against Wireshark.

### Facts

`"facts"` are what questions use. Name them the way you'll use them: `{password}`, `{web_ip}`.

| Fact | Means |
|---|---|
| `{"frame": "login.request", "field": "http.host"}` | What that field shows in that frame. |
| `{"value": "{pass}", "frame": "login.request", "field": "urlencoded-form.value"}` | The value, and where it is. **ForgeRange checks that it really is there** (also inside Base64, for Basic auth). |
| `{"value": "3"}` or `{"value": "{far.hops}"}` | Just a value. It points at no frame. |
| `{"frame_number": "login.request"}` | That frame's number. |
| `{"count": {"protocol": "DNS"}}` | How many frames. Narrow it with `step`, `label` (`"syn"`, or `"request*"` for request1, request2 ...) and/or `protocol` (the Protocol column). `{}` counts every frame. |

Also: `kind` (`text` unless you say `ip`, `mac` or `number`; counts and frame numbers are numbers),
`filter` (a display filter shown with the answer; may use values), `choices` (for a text fact: 2 to 12
answers shown as buttons), and `about` (a note for other authors).

A fact must exist in **every** try. If a step runs a random number of times, point facts at its first run.

### Limits

Up to 40 hosts, 60 values, 80 steps, 80 facts and 3000 frames. A message holds 1400 bytes.
The checker says which step or fact is wrong, and why.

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
python tools/validate.py --write              # every check ForgeRange does, and the catalog
python tools/validate.py --show <pack-id>     # one real try: the frames, each question, its answer and where it is
python tools/validate.py --show <pack-id> --seed 7 --out try7.pcap
                                              # another try; open try7.pcap in Wireshark
python -m pytest -q tools/tests
python tools/check_attack.py                  # if you used attack: IDs
```

`tools/pcapkit/` is a copy of ForgeRange's own capture engine, so these are the checks ForgeRange runs
when a teacher loads the pack, and `--show` makes the same kind of capture a student gets. The checks
make 8 sample captures: every recipe step must work and every fact must really be where it says.

Read the `--show` output out loud, like a student would, for a few seeds. If a question could mean two
things in any of them, rewrite it. If you have Wireshark, open a try with `--out` and find each answer
yourself.

Then load the pack from `main` in ForgeRange's Content library and play it as a student.

## Changing an exercise

- **Never change an `id`** (pack or question).
- Bump `version` for every change (fix `1.0.1`, new questions `1.1.0`, rework `2.0.0`).
- When a teacher loads a new version, students with a try still open are asked to start a new one,
  because the questions may have changed. Finished tries and their scores stay.
