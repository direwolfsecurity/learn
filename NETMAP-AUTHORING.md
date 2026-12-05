# Writing a network map exercise

A network map exercise is a pack of type `netmap`: `packs/netmap/<id>/pack.json` and `map.json`.
It is for reading and building **small** networks, the size of a classroom, a home or a small office:
an edge router, a firewall, a DMZ, a few switches and hosts. Not campus, MAN or WAN designs.

There are two modes:

| Mode | What the student does | Scored by |
|---|---|---|
| `read` | Looks at a map and answers questions: "You are PC-2. What is your default gateway?" They type an address, pick a choice, or **click a device on the map**. | Questions, like PCAP exercises: 2 tries each, a hint or a second try is worth half. |
| `build` | Drags parts (router, firewall, switches, hosts) into zones (Outside, DMZ, Inside ...) and clicks two devices to run a cable. | Goals, checked by rules. A few checks per try (default 3). A goal met on the first check with no hint is worth full points, later or after its hint half. |

A **read** map gets new addresses for every student and every try, so answers can't be shared.
ForgeRange works out every answer from that try's map: you never type an answer in.

Try a pack while you write it:

```
python tools/validate.py                                  # all checks (CI runs this)
python tools/validate.py --facts <id>                     # every {fact} a read map's questions can use
python tools/validate.py --show <id> --seed 3             # one real try: addresses, questions, answers
```

`tools/netmapkit/` is ForgeRange's own engine, so a try here is what a student gets with that seed.
Don't edit it: ForgeRange copies it over (`scripts/netmap_exercise.py export-kit`).

## The grid and zones

The map is a grid **12 cells across and 8 down**. A device sits in one cell: `"at": [column, row]`,
counted from 0 (top left is `[0, 0]`, bottom right `[11, 7]`). Leave a free cell between devices
so their addresses have room. Addresses print under a device, so keep the bottom row for hosts
with one address.

Zones are rectangles of cells: `"area": [column, row, width, height]`. They may not overlap.
A device is in the zone whose area holds its cell. The usual layout:

```json
"zones": [
  { "id": "outside", "name": "Outside", "area": [0, 0, 3, 8] },
  { "id": "edge",    "name": "Edge",    "area": [3, 0, 2, 8] },
  { "id": "dmz",     "name": "DMZ",     "area": [5, 0, 7, 3] },
  { "id": "inside",  "name": "Inside",  "area": [5, 3, 7, 5] }
]
```

Device kinds: `internet`, `router`, `firewall`, `switch`, `wireless`, `server`, `pc`, `laptop`,
`printer`, `iot` (cameras, smart TVs, Cyber City boards). Routers and firewalls can be gateways.

## A read map

```json
{
  "mode": "read",
  "intro": "You are the PC with the ring. Every try has new addresses.",
  "values":   { "team": { "min": 101, "max": 114 }, "size": { "pick": [24, 25, 26] } },
  "zones":    [ ... ],
  "networks": [ { "id": "inside-net", "name": "Inside", "cidr": "192.168.{team}.0/{size}" } ],
  "devices":  [
    { "id": "fw",  "kind": "firewall", "name": "FW-{team}", "at": [4, 4],
      "ports": [ { "net": "inside-net", "host": 1 } ] },
    { "id": "pc2", "kind": "pc", "name": "PC-2", "at": [8, 7], "you": true, "dns": "dns",
      "ports": [ { "net": "inside-net", "host": { "min": 2, "max": -2 } } ] }
  ],
  "links": [ ["fw", "sw-in"], ["sw-in", "pc2"] ],
  "show_prefix": true,
  "questions": [ ... ]
}
```

- **values** are rolled every try: `{"min": a, "max": b}` or `{"pick": [...]}`. Use them as `{team}` in
  a network's `cidr`, a device's `name`, or a port's `host`. A value is also a fact (`{team}`).
- **networks**: `cidr` with values, like `192.168.{team}.0/{size}` (a new size every try is good
  subnetting practice). A cidr with host bits set means the network that holds that address, so
  `10.{a}.{b}.{c}/26` with random `a`, `b`, `c` is a random /26.
- **ports**: one per network the device is on. `host` says which address:
  `1` the first after the network address (the usual gateway), `-1` the last before the broadcast,
  `"{team}"` a value, or `{"min": 10, "max": -2}` a random free address in that span (negatives count
  back from the end, so this works for any prefix). `"hide": true` keeps an address off the map.
- **you**: the student's own device, drawn with a ring. Its facts are also `you.*`.
- **gateway**: left out, a device's gateway is the one router or firewall on its first network.
  Name it (`"gateway": "fw"`) when there are two.
- **dns**: the device it uses for DNS.
- **links**: the cables to draw, `["a", "b"]`.

Ids of values, networks and devices must all be different, and none may be `you`.

### Facts

`python tools/validate.py --facts <id>` lists them all with one try's values. For a device `d`:

| Fact | What |
|---|---|
| `d.name`, `d.zone` | Its name; its zone's name (asked as a choice of all zones) |
| `d.device` | The device itself: the student **clicks** it on the map |
| `d.ip`, `d.cidr` | Its first address; that address with its prefix (`192.168.5.20/24`) |
| `d.<network>.ip` | Its address on one network (`fw.inside-net.ip`) |
| `d.net`, `d.network`, `d.mask`, `d.prefix`, `d.broadcast`, `d.hosts` | About its first network |
| `d.gateway`, `d.gateway_device` | Its default gateway's address on its network; the gateway device (click) |
| `d.dns`, `d.dns_device` | Its DNS server's address (on its own network if it has one there); the DNS device (click) |

For a network `n`: `n.name`, `n.cidr`, `n.network`, `n.mask`, `n.prefix`, `n.broadcast`, `n.first`,
`n.last`, `n.hosts` (usable addresses).

### Questions

```json
{
  "id": "default-gateway",
  "ask": "You are {you.name}. What is your default gateway?",
  "answer": "you.gateway",
  "hint": "Switches don't route. Follow your cable past the switch.",
  "explain": "{fw.name} is the only way off {you.net}. Its address there, {you.gateway}, is your gateway.",
  "points": 1,
  "frameworks": ["cte:504"]
}
```

- `answer` is a fact **name**. Its kind decides how the student answers: an address box (ip),
  an address with a slash (cidr), a number, a choice (zones), or a click on the map (device).
- `ask` and `hint` must never show the answer. The checker makes 8 sample tries and refuses a
  question whose words give it away.
- Reading the map is the point: asking for an address printed on the map is fine when the student has
  to work out *which* one (the firewall's outside address among its three).
- Every question gets an `explain`. Most get a `hint` that says where to look.

## A build map

```json
{
  "mode": "build",
  "intro": "Build a small office network with a DMZ. You have 3 checks.",
  "zones": [ ... ],
  "fixed": [ { "id": "internet", "kind": "internet", "name": "Internet", "at": [1, 1] } ],
  "parts": [ { "id": "firewall", "kind": "firewall", "name": "Firewall" }, ... ],
  "goals": [
    { "id": "web-in-dmz", "text": "The web server is in the DMZ.",
      "rule": { "in_zone": { "devices": ["web"], "zone": "dmz" } },
      "hint": "The DMZ is the area at the top right." }
  ],
  "checks": 3,
  "solution": { "at": { "firewall": [4, 4], ... }, "links": [ ["internet", "router"], ... ] },
  "explain": "Shown when the try is done."
}
```

- **fixed** devices are already on the map (the Internet). **parts** are what students place.
- **solution** is one working answer. The checker makes sure it meets every goal, and that an empty map
  does not. Students see it when their try is done.
- Write goals as plain sentences a student can act on. Each goal has one **rule**:

| Rule | Meaning |
|---|---|
| `{"placed": ["a", "b"]}` | These are on the map |
| `{"in_zone": {"devices": ["a"], "zone": "dmz"}}` | Each sits in that zone |
| `{"linked": ["a", "b"]}` | A cable runs between them |
| `{"not_linked": ["a", "b"]}` | Both are placed and there is no cable between them |
| `{"plugs_into": {"devices": ["pc1"], "kind": "switch"}}` | Each has a cable, and every cable goes to that kind (or a list of kinds) |
| `{"links": {"device": "fw", "min": 3, "max": 3}}` | How many cables it has |
| `{"reaches": ["a", "b"]}` | Some path of cables joins them |
| `{"only_through": {"from": "pc1", "to": "web", "via": "firewall"}}` | Joined, and every path goes through `via` |
| `{"all": [rule, ...]}`, `{"any": [rule, ...]}` | Every one / at least one (nest at most 3 deep) |

`only_through` is how "the DMZ is kept apart from Inside" and "inside hosts reach the Internet only through
the firewall" are checked.

## Keep it real, keep it safe

- Use the shape of networks students build in class: one edge, one firewall, team or home networks.
- Use private addresses (10.x, 172.16-31.x, 192.168.x) for inside networks, and the documentation ranges
  (`198.51.100.0/24`, `203.0.113.0/24`, `192.0.2.0/24`) for anything "on the Internet".
  Never a real school's, company's or home's addresses.
- Plain text only, short sentences, no HTML.
