# Tier 2: Front door

| | |
|---|---|
| **Phase** | Individual. The Apache container is a pair group assignment on the shared Proxmox (see Tier 1) |
| **Comes after** | Tier 1 |
| **Unlocks** | Tier 3 |
| **Time** | 1 to 2 days of training, 2 days of building |
| **CIP 11.0901** | 504, 806, 902, 1001, 1002, 1003, 1005 |
| **NOCTI 8148 written** | Competencies 39, 59, 63, 64, 65 (18 of 200 items) |

## The story

> The office is online, and so is everyone else. Scans hit your firewall every hour. Before the company puts
> anything public on the internet, lock the doors: decide who can talk to whom, and close everything else.

## What the team can show at the end

- From outside, nothing answers but ping.
- The DMZ reaches the internet for updates, but can never start a connection to the office.
- The firewall is managed only from inside, only over secure protocols.

## Learn first

| Pack | Type | Status |
|---|---|---|
| `ports-and-services` Ports and services / `service-ports` Service to port | Cards | exists |
| `recon-and-scanning` Recon and scanning | Cards | exists |
| `pcap-port-scan` Read a capture: a port scan | PCAP | exists |
| `netmap-build-dmz` Build it: small office with a DMZ | Map | exists |
| **Firewalls, NAT and the DMZ** | Cards | **new** (also used in Tier 3) |
| **Secure or not? SSH vs. Telnet, HTTPS vs. HTTP, SNMPv3 vs. v1/2** | Cards | **new** (1005) |

## Try it (optional)

| Lab | Status |
|---|---|
| `find-the-service` Find the service | exists |
| `know-your-ports` Know your ports | exists |

## Build

### Network owner

**N1. Let the DMZ out (PAT).**
Goal: servers in the DMZ can reach the mirror for updates.
Do:
```
object network DMZ-NET
 subnet 10.9.9.0 255.255.255.0
 nat (DMZ,outside) dynamic interface
```

**N2. Keep the DMZ out of the office.**
Goal: the DMZ can reach the internet (mirror, resolver), but never start a connection to inside.
Do: an access list on the DMZ interface: allow ping to the office (the test tool stays until Tier 9),
deny everything else to the office, then permit what the servers need out.
```
access-list DMZ_IN extended permit icmp object DMZ-NET object INSIDE-NET
access-list DMZ_IN extended deny ip object DMZ-NET object INSIDE-NET
access-list DMZ_IN extended permit ip object DMZ-NET any
access-group DMZ_IN in interface DMZ
```
Hint: Rules are checked top to bottom; the first match wins. The deny must come before the final permit.

**N3. Shut the front door (but keep ping).**
Goal: from outside, nothing but ping can start a connection in. (Tier 3 opens exactly one door.)
Tool: the `OUTSIDE_IN` access list, open since Tier 0.
Do: add `access-list OUTSIDE_IN extended permit icmp any any`, then `no access-list OUTSIDE_IN extended permit ip any any`.
Expect: the GREY scan in the check finds no services; ping still works everywhere.
Hint: Add the ping rule **before** you remove the open one, or you lose your test tool for a moment.
Then explain in one sentence why nothing else gets in now.

**N4. Manage it the safe way.**
Goal: the firewall is managed only from inside, only over secure protocols.
Do: `ssh 10.10.10.0 255.255.255.0 inside`, `http 10.10.10.0 255.255.255.0 inside`. No `telnet` lines. No `ssh` or `http` on outside.
Expect: SSH from the office PC works; from outside it doesn't (1005: secure vs. insecure, local vs. remote access).

**N5. Save.** `write memory`

### Server owner

**S1. A throwaway web box in the DMZ.**
Goal: a small Ubuntu container running Apache, to test the DMZ rules. Tier 3's real website replaces it.
Do: Ubuntu 24.04 container, 512 MB, bridge `vmbr{seat}`, VLAN tag 50, static 10.9.9.99, gateway 10.9.9.254,
DNS `{resolver}`. Then `apt update` and `apt install apache2`.
Expect: `apt update` works through the mirror; `curl -s localhost` shows Apache's default page.

**S2. Test the walls.**
Goal: prove each rule from both sides.
Do, from the DMZ box: `ping` the office PC (works: ping is allowed on purpose), `curl` or `ssh` to the office PC (fails), `apt update` (works).
Hint: You can't ping the firewall's **inside** address from the DMZ, whatever the rules say: a Firepower only
answers ping on the interface the ping arrives on.
Do, from the office PC: `curl http://10.9.9.99` (works), `ssh 10.10.10.254` to the firewall (works).

**S3. Scan yourself.**
Goal: see your company the way an attacker does.
Tool: nmap from the Kali office PC, against the DMZ box and the firewall's inside address.
Expect: you can explain every open port you find (902).

### Both

**B1. The rule sheet.** One line per rule in the notebook: what it allows or blocks, and why.
This becomes the team's firewall policy (802, 1103).

## Check

| # | Check | How |
|---|---|---|
| C1 | Nothing answers from outside but ping | TCP scan of 192.168.{seat}.1 from GREY: no SSH, Telnet, HTTP, HTTPS or ASDM; ping still answers |
| C2 | The DMZ can get updates | From the DMZ box: `apt update` against `{mirror}` works |
| C3 | The DMZ can't reach the office | From the DMZ box: TCP connections to 10.10.10.0/24 fail (ping still works) |
| C4 | The office can reach the DMZ | From the office PC: `curl http://10.9.9.99` works |
| C5 | The open rule is gone | Oxidized's copy of the config has no `permit ip any any` on any interface |

C5 is a different kind of check: it reads the saved config, not the network. Oxidized already has it.

**All pass:** "The front door is locked." The tile lights up; save point `tier-2`.

## Consequences (red cell)

| Attack | Runs | Hits when | Ticket |
|---|---|---|---|
| Port scan of 192.168.{seat}.1 | hourly | never: noise | none |
| SSH, Telnet and ASDM login tries on 192.168.{seat}.1 | daily | anything answers | Close management on outside; show the `ssh` and `http` lines |

## Instructor notes

- **Source:** based on the teacher-account planning draft (labs branch `fervent-babbage-v60hqk`).
- **Common mistakes:** removing the open rule before adding the ping rule; the DMZ deny placed after the final
  permit; the test container left on VLAN 10.
- **Memory:** about 0.5 GB (the throwaway container).
- **Hand in:** the rule sheet and `show access-list` output.
