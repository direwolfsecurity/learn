# The company ladder

Version 1.0. Students and teachers read these pages in ForgeRange under **Paths**. Sections called
"Instructor notes" show to teachers only.

Each team builds its own company over ten tiers. It starts as an office with no internet and ends as a
working business with its own servers, a spot on the Cyber City table, and a resource it produces for the city.
Along the way, the team learns to defend what it built.

- **The company is the team's own:** its own name, its own domain (`team.lab`), and one or more city tiles
  that light up as it grows.
- **Every team ends with the same core:** a company website, public DNS, mail and a domain controller,
  plus **one specialty server** that gives the company its business (a power plant, a hospital, a school...).
- **Once the specialty server is online, the company produces a resource** on that resource's ClassCoin server.
  It produces only while the service passes its checks.
- **Each team stands alone.** One team is one company, one seat and one score. No headquarters, no branch
  offices, no VPNs between teams: every seat uses the same inside and DMZ networks, so they would collide.

## The seat

Every team has the same addresses.

| Network | VLAN | Subnet | Firepower | Notes |
|---|---|---|---|---|
| inside | 10 | 10.10.10.0/24 | 10.10.10.254 | The office. DHCP pool .50 to .79. Domain controller at .10. |
| DMZ | 50 | 10.9.9.0/24 | 10.9.9.254 | Public servers |
| outside | 100 | 192.168.{seat}.0/24 | 192.168.{seat}.1 | The ISP router is .254: the team router on router networks, the edge on the others |

**Class rule: NAT keeps the last octet.** DMZ `10.9.9.N` is public `192.168.{seat}.N`. Where it can,
the last octet is the service's port number, a memory aid for ports (CIP 502).

| Last octet | Server | Tier |
|---|---|---|
| .23 | Decoy (a fake Telnet box) | 10 |
| .25 | Mail | 5 |
| .50 | Specialty server | 7 |
| .53 | Public DNS for `team.lab` | 4 |
| .80 | Company website | 3 |
| .194 | VPN for remote staff (OpenVPN's port is 1194) | 9 |

The team's Proxmox box gets all three VLANs on one trunk (`vmbr1`, tags 10, 50 and 100). Every team's
Proxmox uses the bridge named `vmbr1`. On your own Paths page, `{proxmox_url}` is a working link to your
team's Proxmox (`https://<your Proxmox>:8006`), filled in from your team's equipment.

Range servers are named by their range address or name: the range resolver (the range's DNS) is **172.16.11.10**,
the package mirror is **mirror.lab**. Only the teacher's syslog host stays a `{range_syslog}` placeholder.

## How the class grows

The class follows a training cycle: individual, then battle buddy, then team.

| Phase | When | Unit | Firewalls (17 students / 25 students) | Proxmox | Tiers |
|---|---|---|---|---|---|
| Individual | Start of the year | 1 student | 17 / 25 | One per pair, shared | Basics (SSH, ASDM, enable, `conf t`), then Tiers 1 and 2. The Kali box and the company web box (Apache) are a pair group assignment |
| Battle buddy | Middle of the year | 2 students (one trio) | 8 / 12 | One per pair | Tiers 3 to 6: website, DNS, mail, directory |
| Team | Final months, to the last week of April | 4 or 5 students (two pairs) | 4 / 5 or 6 | The kept company's | Tiers 7 to 10: specialty, producing, NOC, SOC |
| Red v Blue | Last week of April | Teams | Same | Same | Closes the ladder |
| Projects | May | Any | Any | Any | Special projects and city research |

- **Networks, not desks.** Everything is organized by outside network (`{seat}` in these pages is the network
  number: 105 means 192.168.105.0/24). Some networks have a team router in front of the firewall from day 1
  (in the Dire Wolf room: 101, 103, 105, 107, 201, 203 and 205).
- **Company networks.** Before the year starts, the teacher picks one network per future pair as its company
  network and cables the pair's Proxmox to that firewall. Pick them so that every final team will include at least
  one company on a router network.
- **Individual phase:** each student builds Tiers 1 and 2 on their own firewall. The Kali box and the company web
  box are built together by the future pair on its shared Proxmox (on the company network), as practice for
  working in pairs. The web box the pair builds in Tier 2 is the same box the website runs on from Tier 3 on; it
  is not thrown away. A student whose firewall has no Proxmox checks it with a laptop on its inside port.
- **Individual to pairs:** the company stays on the company network. The partner's firewall (half of them) is
  powered down and leaves the network. With an odd class the last pair is a trio.
- **Pairs to teams:** two pairs make a team. The old companies stay up. The team keeps the company that sits behind
  a team router (if both do, the team picks), so nothing is recabled. The others stay on the game network,
  unscored, as old assets where red can hide and hop.
- **Red v Blue** closes the ladder in the last week of April.

## The team router

Each router network has a Cisco 2811 between the edge and the firewall: the company's own ISP router. It is cabled and
working from day 1, but it belongs to the teacher, and students can't log in. At the Tier 7 regroup the team gets it:
its network owner gets a login, and the router joins the build in Tiers 9 and 10. Two rules after the handover: leave
the teacher's account and management line alone, and run no routing protocol toward the edge. The build and unlock
steps are in the range repo (`network/devices/team-router/`).

## The tiers

| Tier | Name | The team builds | Firewall change |
|---|---|---|---|
| [0](tier-00-reset.md) | Reset | Nothing: the teacher's start-of-year config | Wide open, ping everywhere |
| [1](tier-01-online.md) | Online | Default route, DNS lookup, PAT, DHCP, the first office PC | None |
| [2](tier-02-front-door.md) | Front door | DMZ PAT, DMZ kept out of the office, management from inside only | Everything closed except ping |
| [3](tier-03-front-page.md) | Front page | The company website at .80 | Opens web |
| [4](tier-04-on-the-map.md) | On the map | Public DNS for `team.lab` at .53 | Opens DNS |
| [5](tier-05-mail-and-locks.md) | Mail and locks | Mail at .25, certificates, HTTPS | Opens mail and HTTPS |
| [6](tier-06-directory.md) | Directory | Samba AD domain controller at inside .10 | None |
| [7](tier-07-open-for-business.md) | Open for business | The specialty server at .50 | Opens the specialty's ports |
| [8](tier-08-producing.md) | Producing | ClassCoin miner on the specialty server | Lets the miner out |
| [9](tier-09-noc.md) | NOC | Monitoring, backups, VPN at .194 | Ping from the internet off; VPN opens |
| [10](tier-10-soc.md) | SOC | Central logs, IDS, decoy at .23, incident response | Decoy opens |

## The shape of every tier

1. **Story:** a short note from the boss: what the company needs next, and why.
2. **Learn first:** Learn packs to do before building. Recommended, never locked.
3. **Try it (optional):** a Practice lab on a throwaway VM, where breaking things is free.
4. **Build:** steps for the network owner, the server owner and both. Each step has a **goal**, **tool**,
   **do**, **expect** and **hint**. The team's Dreyfus level decides how much of the *do* and *hint* it sees.
   The *do* lines here are what a level 1 team sees.
5. **Check:** tests run from GREY (check.lab), the way a customer would see the company. A test from the
   team's own inside network never counts.
6. **Save point:** taken the first time every check passes. Oxidized tags the Firepower config and Proxmox
   snapshots the team's machines, both named `tier-N`. The teacher can roll a team back to any save point.
7. **Consequences:** red cell plays that start once the tier passes (see [red-side.md](red-side.md)).
8. **Instructor notes:** prep, common mistakes, what to hand in, how much memory the tier adds.

The tier's service checks then join the scored list (see [service-checks.md](service-checks.md)).

## The specialty menu

Teams pick their specialty from this list, first come, first served: one team per resource.
Every server installs without Docker.

| Company | Specialty server | City tile | Resource (ClassCoin skin) |
|---|---|---|---|
| Power plant | OpenPLC + FUXA | Hydro or power plant | Electricity |
| Water works | OpenPLC + FUXA | Water and pump station | Water |
| Farm co-op | OpenPLC + FUXA (irrigation) | Farm | Corn |
| Fuel company | OpenPLC + FUXA | Gas station | Oil |
| Hospital | OpenEMR | Hospital or clinic | Patients (new skin) |
| School | Moodle + RosarioSIS | School | Diplomas (new skin) |
| 911 dispatch | TicketsCAD + FreePBX | Fire or police station | Calls Answered (new skin) |
| Transit | Traccar | Train, bus or police cars | Rides (new skin) |
| City hall | FixMyStreet + Koha | City hall and library | Research Credits |
| Store | OSPOS | Store | ClassCoin |
| Bank | Apache Fineract | Bank | ClassCoin |

## The ClassCoin hook

In Tier 8 the specialty server becomes a mining rig on its resource's ClassCoin server
(see [tier-08-producing.md](tier-08-producing.md)). Production flows only while the specialty service passes
its checks. Anyone who breaks into the server can plant a flag and take a share of what it makes.
Resources are never grades: ClassCoin's rule that coins never turn into grades applies to every skin.

## Other files

- [service-checks.md](service-checks.md): the four-level checks every scored service gets.
- [red-side.md](red-side.md): the automated red cell, the red ledger, and handing red to the students.
- [crosswalk.md](crosswalk.md): which CIP 11.0901 tasks each tier gives evidence for.
