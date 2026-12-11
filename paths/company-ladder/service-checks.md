# Service checks

**Draft.**

One checker scores every team's services every 15 minutes (a scoring round), at four levels. Each level
depends on the one before it:

1. **Ping:** the address answers (until Tier 9 turns ping off; from then on, checks start at level 2).
2. **Handshake:** the TCP handshake (SYN, SYN/ACK, ACK) completes on the service's port.
3. **Health:** the service does its basic job (a page loads, a login works).
4. **Integrity:** a known record matches its baseline.

## No round 0 to chase

- **The list writes itself.** Every team uses the same addresses, and ForgeRange knows the seats and teams, so
  team × service × address comes out of the team list. No spreadsheets.
- **We plant the baseline.** Our own packages and sample data carry a marker or record for each team, the same way
  Practice labs inject a flag for each student. The integrity answer is known before the server exists.
- **A service registers itself by passing its tier.** The tier check is that service's round 0. Once it passes,
  the service joins the scored list.
- **One checker, three users:** the ladder (did the tier pass?), ForgeRange's scoring rounds (as evidence) and the
  ClassCoin production gate (Tier 8). The checker is a module outside ForgeRange's core.
- **The screen** is a teams × services grid with one mark per level. It uses no green for "up": in our design rules,
  green means territory held, nothing else.

## Core services

| Service | Address | 1 Ping | 2 Handshake | 3 Health | 4 Integrity (baseline) |
|---|---|---|---|---|---|
| Website | 192.168.{seat}.80 | Echo reply | TCP 80 (443 from Tier 5) | HTTP 200 | The page has the team's marker; from Tier 5, a valid range certificate |
| DNS | .53 | Echo reply | TCP and UDP 53 | SOA for `team.lab` | `www.team.lab` resolves to .80 |
| Mail | .25 | Echo reply | TCP 25 | SMTP banner, EHLO | A test message to `boss@team.lab` arrives and reads back |
| Directory | inside 10.10.10.10 | From the team's Proxmox | TCP 389 and 88 | LDAP bind with the check account | A seeded user and group exist |
| Specialty | .50 | Echo reply | The app's public port | Login or status page answers | A seeded record matches (below) |
| VPN | .194 | Off (Tier 9) | UDP 1194 | Handshake starts | The check account connects |
| Office PC | inside, DHCP | From the team's Proxmox | None | Has a lease | Reaches check.lab through PAT |

Inside services are checked from the team's Proxmox box, never from GREY.

## Specialty integrity checks

| Specialty | Integrity check |
|---|---|
| OpenPLC + FUXA | A seeded register reads its known value; the status page shows it |
| OpenEMR | A seeded patient record matches |
| Moodle + RosarioSIS | A seeded course and student exist |
| TicketsCAD + FreePBX | A seeded call is listed; the PBX answers SIP |
| Traccar | A seeded vehicle reports its last position |
| OSPOS | A seeded item has its price |
| Fineract | A seeded account has its balance |
| FixMyStreet + Koha | A seeded report and a catalog record exist |

After the regroup into teams of 4 or 5, the companies not chosen stay up and stay in the checker, unscored,
so the teacher can see what red is using them for.
