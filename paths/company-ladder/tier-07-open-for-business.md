# Tier 7: Open for business

| | |
|---|---|
| **Phase** | Team (4 or 5 students). First tier as a team |
| **Comes after** | Tier 6 |
| **Unlocks** | Tier 8 |
| **Time** | 2 days of training, 4 to 5 days of building |
| **CIP 11.0901** | 410, 510, 1001, 1002, 1006 |

## The story

> Two or three small companies just became one. The new company won a city contract: it now runs the city's
> [power plant, water works, hospital records, 911 dispatch...]. It has to work every minute, and it has to be safe.

## Regroup (before the build)

- The team keeps the company that sits behind a team router (if both do, the team picks). Its name, domain and
  network carry forward, and nothing is recabled.
- The other companies **stay up**, unscored, on the game network. They are old assets: red cell may use them to hide
  and hop. The team may harden them or leave them; it may not turn them off.
- The team picks its specialty from the menu (first come, first served, one team per resource) and tells the teacher.
- New roles: the team assigns a network owner, a server owner, a specialty owner and (with 5) a security lead.
- **The router handover.** The teacher gives the network owner a login on the team router (`RT-{seat}`) at the
  console. The team reads its config, draws it into the network diagram and changes nothing yet. Rules: leave the
  teacher's account and management line alone, and no routing protocol toward the edge.

## What the team can show at the end

- The specialty server runs at .50, loaded with the city's sample data.
- Its users reach it the way they should, and nobody else reaches it at all.
- Staff log in with domain accounts where the app supports it.
- There is a tested backup.

## Learn first

| Pack | Type | Status |
|---|---|---|
| `defend-and-detect` Defend and detect | Cards | exists |
| `attack-tactics` The ATT&CK tactics | Cards | exists |
| **Hardening a server: least privilege, updates, default passwords** | Cards | **new** (1006) |
| **Your specialty in 20 cards** (one small pack per specialty) | Cards | **new** |

## Try it (optional)

| Lab | Status | What |
|---|---|---|
| `pop-the-box` Pop the box: a weak SSH password | exists | Why default and weak passwords lose |
| `apache-path-traversal` Walk out of the web root | exists | Why an old version of an app is dangerous |

## Build

| Placeholder | Address |
|---|---|
| `{spec_ip}` | 10.9.9.50 |
| `{spec_public}` | 192.168.{seat}.50 |

### Specialty owner

**P1. Make the server.** In [your team's Proxmox]({proxmox_url}) (`https://<your Proxmox>:8006`), make a VM or
container for the specialty:
- **Size** (CPU, memory) from the specialty table below; **disk** at least 20 GB (more for a database-heavy app).
- **Template/ISO** Ubuntu 24.04, **password** `chiapet`.
- **Bridge** `vmbr1`, **VLAN tag** `50` (the DMZ); **IPv4** static `{spec_ip}/24` (type the `/24`),
  **gateway** `10.9.9.254`; **DNS** `172.16.11.10` (on a container, the DNS tab).

**P2. Install it without Docker**, from the vendor's packages or the range's own `dw-` package for that specialty.

**Expect:** the app's login or status page answers on `{spec_ip}`.

**P3. Load the city's data.** `apt install dw-seed-<specialty>` loads the sample data and the team's integrity
record (see service-checks.md).

**Expect:** the seeded record shows in the app.

**P4. Change every default password**, and remove sample admin accounts the app ships with.

**P5. Domain logins** where the app supports LDAP: point it at the DC over LDAPS (add .50 to the Tier 6 DMZ hole).

### Network owner

**N1. Publish only what users need.** Static NAT .50 and access rules for exactly the specialty's public ports (table below).

**N2. Keep everything else private.** Admin pages, databases and PLC protocols stay closed from outside. Prove it with nmap from GREY's view (check.lab's "is it up" page) and from the old companies.

**N3. Save.** `write memory`

### Server owner

**S1. Back it up.** A scheduled backup of the specialty's data to a container on inside. Restore it once to a scratch container and check the seeded record.

### Security lead

**L1. Know your app's history.** Find the app's version and look up its known vulnerabilities. Write down which apply and what you did.

## The specialties

| Specialty | Server | Size | Public ports | Stays private |
|---|---|---|---|---|
| Power plant, water works, farm, fuel | OpenPLC + FUXA | 1 to 2 GB | HTTPS status page only | OpenPLC editor (8080), FUXA (1881), Modbus (502) |
| Hospital | OpenEMR | 2 to 4 GB | HTTPS patient portal | Admin pages, MySQL |
| School | Moodle + RosarioSIS | 2 to 4 GB | HTTPS (both) | Databases, admin |
| 911 dispatch | TicketsCAD + FreePBX | 2 GB | HTTPS, SIP (5060) and RTP to the range phone network | PBX admin, MySQL |
| Transit | Traccar | 1 GB | HTTPS, the device port (5055) | Admin |
| City hall | FixMyStreet + Koha | 2 GB | HTTPS (both) | Staff interfaces, databases |
| Store | OSPOS | 1 GB | HTTPS | Database |
| Bank | Apache Fineract | 4 GB | HTTPS (web app) | API admin, database |

The OpenPLC companies can drive a real city tile: the PLC runtime can run on the tile's Pi, so the company's
server controls something people can see on the table.

## Check

| # | Check | How |
|---|---|---|
| C1 | The service answers | check.lab: the specialty's health test (login or status page) on `{spec_public}` |
| C2 | The data is right | check.lab: the specialty's integrity test against the seeded record |
| C3 | Only public ports are open | A TCP scan of `{spec_public}` from GREY finds only the table's public ports |
| C4 | No default passwords | check.lab tries the app's published default logins; all fail |
| C5 | The backup restores | The team shows a restored copy with the seeded record (instructor sign-off) |

**All pass:** "Open for business." The company's specialty tile lights up; save point `tier-7`. The specialty joins the scored services.

## Consequences (red cell)

| Attack | Runs | Hits when | Ticket |
|---|---|---|---|
| Default-password tries on the app | daily | a login works | Change it; list every account the app has |
| Known-CVE probes for the app's version | daily | the app is vulnerable | Patch or block; write down which |
| Scan for private ports (databases, Modbus, admin pages) | daily | one answers from outside | Close it, show the rule |
| Land on an old company and look for a way in | weekly | a path to the final build exists | Close the path; decide what to do with the old company |

## Instructor notes

- **Before the tier:** `dw-seed-<specialty>` packages built with a per-team integrity record; check.lab's health
  and integrity tests for each specialty.
- **Common mistakes:** publishing the whole server instead of one port; the app's own database listening on all
  addresses; forgetting the app's built-in admin account.
- **Memory:** 1 to 4 GB, by specialty.
- **Hand in:** the version and vulnerability notes, and the restore test.
- **Router handover:** unlock steps in the range repo, `network/devices/team-router/README.md`. Do it at the console,
  not with rangeplay (rangeplay logs commands, passwords included). Oxidized keeps backing the router up; a failed
  backup means the team changed the teacher's login.
