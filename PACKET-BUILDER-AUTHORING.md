# Writing packet builder puzzles

A packet builder pack (type `packets`) is a set of puzzles. Each puzzle shows the student a packet, like a
TCP SYN, a ping, an ARP request or a DNS query, and the student builds the packet that answers it: drag
values into the boxes (from the packet or from a **value tray**), or type them, set the TCP flags, pick choices
like the ICMP type, and for some puzzles add the layers too.

ForgeRange rolls new hosts, addresses, ports and numbers for **every try**, so answers can't be shared or
memorized. You don't write values; you write **templates**.

Scoring is the same as PCAP exercises: two tries per puzzle. After a wrong first try the wrong boxes are marked
(not what goes in them). Right on the first try with no hint = full points; after a hint or on the second
try = half. Then the puzzle closes and shows the right packet, a "why" for each field, and the explanation.

Same rules as every pack: one idea per puzzle, short plain sentences, high school reading level
(see [AUTHORING.md](AUTHORING.md)). Never change a puzzle `id` once released: progress is kept under it.

## The files

```
packs/packets/<id>/
  pack.json      "type": "packets" (schema/pack.schema.json)
  builder.json   hosts, values and puzzles (schema/packet-builder.schema.json)
```

## builder.json

```json
{
  "intro": "Build the packet that answers each one.",
  "hosts": {
    "pc":  {"os": "windows", "name": ["laptop-3", "lab-pc-12"]},
    "web": {"os": "linux", "name": "intranet"},
    "far": {"internet": true, "os": "linux", "hops": 8}
  },
  "values": {
    "eph":  {"number": [49152, 65535]},
    "cseq": {"number": [1000, 4000000000]},
    "sseq": {"number": [1000, 4000000000]},
    "port": {"pick": [80, 443]}
  },
  "puzzles": [
    {
      "id": "syn-ack",
      "title": "Answer the SYN",
      "points": 2,
      "ask": "{pc.name} opens a connection to {web.name} on port {port}. You are {web.name}. Build the SYN-ACK.",
      "hint": "Swap the MACs, the IPs and the ports. Ack = the SYN's sequence number + 1.",
      "explain": "Its acknowledgment number is {cseq} + 1 = {cseq+1}.",
      "frameworks": ["cte:501"],
      "given": [
        {"label": "SYN from the laptop", "from": "pc", "to": "web", "layers": ["eth", "ip", "tcp"],
         "fields": {"tcp.sport": "{eph}", "tcp.dport": "{port}", "tcp.seq": "{cseq}", "tcp.ack": "0",
                    "tcp.flags": "SYN"}}
      ],
      "reply": {
        "from": "web", "to": "pc", "layers": ["eth", "ip", "tcp"],
        "fields": {"tcp.sport": "{port}", "tcp.dport": "{eph}", "tcp.seq": "{sseq}", "tcp.ack": "{cseq+1}",
                   "tcp.flags": "SYN, ACK"},
        "show": ["eth.type", "ip.proto"],
        "any": ["tcp.seq"],
        "why": {"tcp.ack": "The SYN's sequence number + 1."}
      },
      "decoys": ["{cseq}", "{cseq+2}", "128"]
    }
  ]
}
```

### Hosts

The computers in the story, by a short name. Every try puts them on a new private network with new IPs and
MACs. A **gateway** (a Cisco router at `.1`) is always there; you don't list it.

| Key | What |
|---|---|
| `os` | `windows` (TTL 128), `linux` (64), `macos` (64), `cisco` (255) |
| `vendor` | Sets the first half of the MAC: Apple, Cisco, Dell, Google, HP, Lenovo, Raspberry Pi, VMware |
| `name` | A name, or a list to pick one from every try |
| `internet` | `true`: an internet address (RFC 5737, never a real one). On the local network its packets come from the gateway's MAC |
| `hops` | Internet hosts only: routers in between (random 5 to 11 if left out) |

Use them in templates: `{pc.ip}`, `{pc.mac}`, `{pc.name}`, `{pc.os}`, `{pc.vendor}`, `{pc.ttl}` (the TTL it
starts with), `{pc.hops}`, `{pc.ttl_here}` (the TTL its packets have when they reach the local network:
`ttl - hops`). `{gateway.ip}` and `{gateway.mac}` always work.

### Values

Random every try: `{"number": [min, max]}` or `{"pick": [...]}`. Use `{name}` in any template, and `+N` or `-N`
on numbers: `{cseq+1}`. TCP sequence numbers wrap around at 4294967296 by themselves.

### Packets: layers and fields

`layers` is the stack, outside layer first. Allowed stacks:

```
eth arp          eth ip icmp      eth ip tcp      eth ip udp      eth ip udp dns
                 ip icmp          ip tcp          ip udp          ip udp dns
```

Fields (the full list with Wireshark names and choices is in `schema/packet-builder.json`):

| Layer | Fields |
|---|---|
| `eth` | `eth.src`, `eth.dst` (MAC), `eth.type` (IPv4 or ARP) |
| `arp` | `arp.op` (request or reply), `arp.sender_mac`, `arp.sender_ip`, `arp.target_mac`, `arp.target_ip` |
| `ip` | `ip.src`, `ip.dst`, `ip.ttl`, `ip.proto` (ICMP, TCP or UDP) |
| `icmp` | `icmp.type` (Echo reply, Destination unreachable, Echo request, Time exceeded), `icmp.code`, `icmp.id`, `icmp.seq` |
| `tcp` | `tcp.sport`, `tcp.dport`, `tcp.seq`, `tcp.ack`, `tcp.flags` (SYN, ACK, FIN, RST, PSH, URG) |
| `udp` | `udp.sport`, `udp.dport` |
| `dns` | `dns.id`, `dns.qr` (query or response), `dns.name`, `dns.answer` (an IP; leave it out of a query) |

**`from` and `to` fill in the rest**: `eth.src`/`eth.dst` (an internet host's MAC is the gateway's),
`ip.src`/`ip.dst`, `ip.ttl` (`ttl_here` of the sender), ARP sender MAC/IP and target IP, plus `eth.type` and
`ip.proto` from the next layer. Anything in `fields` wins. Every other field must be set in `fields`.

Write choices by word or number: `"Echo reply"` or `"0"`, `"reply"` or `"2"`. Flags: `"SYN, ACK"`.

### A puzzle

| Key | What |
|---|---|
| `id` | lowercase words and dashes; never change it |
| `title` | a few words: "Answer the SYN" |
| `ask` | who the student is and what to build. Templates work. |
| `hint` | optional; costs half the points. Says where to look or what rule to use, not the answer. |
| `explain` | shown when the puzzle closes. Use templates so it shows this try's real numbers. |
| `points` | 1 to 5, default 1 |
| `frameworks` | optional, like `cte:501` |
| `given` | 1 to 4 packets the student sees (a handshake so far, for example). Each may have a `label`. |
| `reply` | the right answer, written like a given packet, plus: |
| `reply.show` | fields filled in for the student (keep the puzzle about one idea) |
| `reply.any` | fields where any valid value is right (a server's own starting sequence number) |
| `reply.why` | one short line per field, shown with the answer |
| `reply.build_layers` | `true`: the student adds the layers too (then `show` must be empty) |
| `decoys` | up to 12 wrong values for the tray: the classic mistakes |

### The value tray

ForgeRange fills the tray with the reply's values that are **not** in the given packet (TTL 64, `{cseq+1}`, a
MAC the student hasn't seen), plus your `decoys`, shuffled. Values that are in the given packet aren't in the
tray: the student drags them from the packet, which is the lesson (swap them). Flags and choices are never in
the tray. Good decoys are the mistake you expect: `{cseq}` and `{cseq+2}` next to `{cseq+1}`, 128 next to 64,
`ff:ff:ff:ff:ff:ff` in an ARP reply, the gateway's IP where the server's belongs.

## Check your work

```
python tools/validate.py --write
python -m pytest -q tools/tests
python tools/validate.py --show packets-tcp-handshake --seed 3
```

`--show` makes a real try with ForgeRange's own engine (`tools/packetkit/`) and prints every puzzle with its
answer, `[shown]` and `[any]` fields, and the tray. Try a few seeds. For each puzzle ask: can a student work
out every blank box from the given packet, the ask, or the tray? Is there only one right answer (or is the
field `any`)?
