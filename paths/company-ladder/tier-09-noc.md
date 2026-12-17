# Tier 9: NOC

| | |
|---|---|
| **Phase** | Team |
| **Comes after** | Tier 8 |
| **Unlocks** | Tier 10 |
| **Time** | 2 days of training, 3 days of building |
| **CIP 11.0901** | 802, 804, 806, 1003, 1009, 1105 |

## The story

> Last Tuesday the specialty server was down for an hour, and we found out when the city called. The company
> is too big to watch by hand. Know when something breaks before a customer does, be able to bring it back,
> and let staff work from home without opening the doors.

## What the team can show at the end

- A monitoring screen shows every server and the firewall, and alerts the team when one fails.
- Backups run on a schedule, and a restore has been tested.
- Staff connect from outside through the VPN with their domain login.
- The firewall no longer answers ping from the internet.

## Learn first

| Pack | Type | Status |
|---|---|---|
| **Monitoring: SNMP versions, agents, baselines, alerts** | Cards | **new** (804, 806) |
| **Backups and disaster recovery: 3-2-1, RPO, RTO, UPS** | Cards | **new** (1009) |
| **VPNs: site-to-site vs. remote access** | Cards | **new** (1003) |
| **Read a capture: SNMPv2 vs. SNMPv3** | PCAP | **new** |

## Try it (optional)

| Lab | Status | What |
|---|---|---|
| **Read the community string** | **new** | A device on SNMPv2 with the default community: what anyone on the network can read |

## Build

### Server owner

**S1. The monitoring server.**

**Do:** in [your team's Proxmox]({proxmox_url}) (`https://<your Proxmox>:8006`), make an **inside** VM for Zabbix:
- **Name** `noc`, **ISO** Ubuntu 24.04 Server, **password** `chiapet`.
- **CPU** 2 cores, **memory** 2 GB, **disk** 30 GB (Zabbix's database grows).
- **Bridge** `vmbr1`, **VLAN tag** `10` (inside); **IPv4** static `10.10.10.20/24`, **gateway** `10.10.10.254`,
  **DNS** `10.10.10.10` (the domain controller, from Tier 6).

Then install Zabbix from its official packages (no Docker).

**Expect:** the Zabbix web page opens from the office PC.

**S2. Watch everything.** Zabbix agents on every server; a host for each service with a check that matches the
scored checks (ping, port, health).

**Expect:** every host is up on the dashboard; stopping a service raises a problem within 2 minutes.

**S3. Alerts.** Send problems by email to the team's `noc@{domain}` mailbox.

**S4. Backups.** Scheduled backups of the website, zone file, mail, the DC and the specialty, to a backup container on inside. Restore one to a scratch container.

### Network owner

**N1. SNMPv3 on the Firepower.** A v3 user with auth and privacy for Zabbix only (no v1/v2c community).

**Expect:** Zabbix reads the interface counters; an SNMPv2 query is ignored.

**N2. The VPN for remote staff.**

**Goal:** staff connect from outside with their domain login and land on inside.

**Do:** OpenVPN on a DMZ container (`vmbr1`, tag 50, static `10.9.9.194/24`, gateway `10.9.9.254`, DNS `172.16.11.10`,
password `chiapet`), published as `.194` with UDP 1194, logins checked against the DC, and a VPN pool that does
not overlap the office.

**Hint:** The Firepower can be a VPN server too, but a VPN on its own server keeps the firewall config simple and the logins in the directory.

**N3. Stop answering ping from the internet.**

**Do:** remove `permit icmp any any` from `OUTSIDE_IN` and `icmp permit any outside`. Remove the DMZ-to-office ping rule.

**Expect:** ping from GREY to 192.168.{seat}.1 and the public servers gets no reply; monitoring still sees everything.

**Hint:** Monitoring now does ping's job. This is the last step of the lockdown plan.

**N4. Watch the router too.** An SNMPv3 user on the team router for Zabbix, and the router's log sent to the
team's monitoring as well as to the range.

**Expect:** Zabbix shows the router's two interfaces; unplugging the firewall's cable raises a problem.

**N5. Save.** `write memory` on the firewall and on the router.

### Security lead

**L1. The asset list.** Scan the company's networks and write the inventory: every host, its address, owner, OS and what it runs. Include the old companies (1105).

## Check

| # | Check | How |
|---|---|---|
| C1 | Monitoring sees a failure | The teacher stops a service; the team's Zabbix shows the problem and `noc@` gets mail within 5 minutes |
| C2 | No SNMPv1/v2c | check.lab's SNMPv2 query with common communities gets nothing |
| C3 | The VPN works | check.lab connects to `.194` with the check account and reaches the office PC |
| C4 | Ping is off from outside | No echo reply from 192.168.{seat}.1 or any public server |
| C5 | A restore works | The team shows a restored copy (instructor sign-off) |

**All pass:** "Eyes on everything." Save point `tier-9`. The VPN joins the scored services; checks stop using ping.

## Consequences (red cell)

| Attack | Runs | Hits when | Ticket |
|---|---|---|---|
| Take the specialty down once | once | the team learns of it from the city, not its monitor | Write the timeline: when it broke, when you knew, when it was back |
| SNMP community guessing | daily | any community answers | Remove it; show the v3 config |
| VPN password spraying | weekly | a domain account connects | Lockout and a stronger policy; who was it? |

## Instructor notes

- **Common mistakes:** Zabbix's database filling the disk; the VPN pool overlapping 10.10.10.0/24; removing ping
  before monitoring works; SNMPv3 user created without privacy.
- **Memory:** about 3 GB (monitoring, VPN, backup store).
- **Hand in:** the asset list and the outage timeline.
