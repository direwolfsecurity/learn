# Tier 10: SOC

| | |
|---|---|
| **Phase** | Team |
| **Comes after** | Tier 9 |
| **Leads into** | Red v Blue, last week of April |
| **Time** | 2 days of training, 3 to 4 days of building, then the staged intrusion |
| **CIP 11.0901** | 804, 902, 1006, 1008, 1102 |

## The story

> A customer says their records showed up online. Somebody has been in our network, maybe for weeks. Find out
> how they got in, what they touched, and whether they're still here. Then make sure we'd catch it next time.

## What the team can show at the end

- Logs from every server and the firewall land in one place, with alerts.
- An IDS watches the traffic coming in from the internet.
- A decoy server catches anyone poking around.
- The team found the staged intrusion and wrote it up with a timeline and evidence.

## Learn first

| Pack | Type | Status |
|---|---|---|
| `linux-for-defenders` Linux for defenders | Cards | exists |
| `defend-and-detect` Defend and detect | Cards | exists |
| `pcap-arp-spoofing` Read a capture: ARP spoofing | PCAP | exists |
| **Incident response: steps, evidence, chain of custody** | Cards | **new** (1008) |
| **Read a capture: find the intruder** | PCAP | **new** |

## Try it (optional)

| Lab | Status | What |
|---|---|---|
| **Something happened here** | **new** | An Investigate lab: a box that was broken into; find how, when and what was taken |

## Build

### Server owner

**S1. Central logs and alerts.** In [your team's Proxmox]({proxmox_url}) (`https://<your Proxmox>:8006`), make an
**inside** VM for Wazuh:
- **Name** `soc`, **ISO** Ubuntu 24.04 Server, **password** `chiapet`.
- **CPU** 4 cores, **memory** 8 GB, **disk** 60 GB (the indexer needs room).
- **Bridge** `vmbr1`, **VLAN tag** `10` (inside); **IPv4** static `10.10.10.30/24`, **gateway** `10.10.10.254`,
  **DNS** `10.10.10.10` (the domain controller).

Install Wazuh (manager, indexer and dashboard) from its official packages, no Docker. Agents on every server;
the Firepower sends syslog to it as well as to the range.

**Expect:** a failed SSH login on any server shows in the dashboard within a minute.

**S2. The IDS.** A small **inside** VM for Suricata (`vmbr1`, tag 10, static `10.10.10.31/24`, gateway
`10.10.10.254`, DNS `10.10.10.10`, 2 cores, 2 GB, 20 GB, password `chiapet`) that receives a copy of the outside
traffic, with its alerts sent to Wazuh.

**Expect:** an nmap scan of the public addresses from the Kali box (through the outside) raises alerts.

### Network owner

**N1. Copy the traffic.** Mirror the outside switch port on the Firepower to the IDS's port (`switchport monitor`).

**N2. The decoy.** A fake Telnet server (Cowrie) on a DMZ container (`vmbr1`, tag 50, static `10.9.9.23/24`,
gateway `10.9.9.254`, DNS `172.16.11.10`, 1 core, 512 MB, 8 GB, password `chiapet`), published as `.23` with TCP 23 open.

**Expect:** anything that touches it raises an alert. Nothing real ever talks to it.

**Hint:** A decoy has no business use, so every connection to it is suspicious. That makes its alerts the easiest ones to trust.

**N3. Stop spoofed traffic at the router.** An inbound access list on the team router's uplink (Fa0/0) that
drops packets from outside claiming to come from the company's own addresses: 192.168.{seat}.0/24, 10.10.10.0/24
and 10.9.9.0/24. Log the drops.

**Expect:** normal traffic still flows (the scored checks stay green); the drops show in the router's log.

**Hint:** Only block what can never arrive from outside. The range's "internet" uses 172.16, 192.168 and 10.250
addresses too, so a blanket "block private addresses" rule would cut the company off.

**N4. Save.** `write memory` on the firewall and on the router.

### Security lead

**L1. The runbook.** One page: who is called, what is collected first, how evidence is hashed and stored, who may
restore a server and when.

### Everyone

**E1. The staged intrusion.** Red cell plays a full intrusion against the company at a time the team doesn't know.
The team detects it, follows the runbook, and writes the report: timeline, entry point, what was touched,
evidence with hashes, what was fixed.

## Check

| # | Check | How |
|---|---|---|
| C1 | Logs arrive | check.lab triggers a failed login on each public server; each shows in Wazuh |
| C2 | The IDS sees scans | check.lab's scan of the public range raises a Suricata alert |
| C3 | The decoy alerts | check.lab touches .23; an alert appears |
| C4 | The intrusion report | Graded against the red ledger: entry point, timeline and touched systems match (instructor) |

**All pass:** "We'd catch it." Save point `tier-10`. The decoy is checked but never scored as a service.

## Consequences (red cell)

From here, red cell's full plays run against every company. Each one is an incident to investigate and close
with a written answer (1008, 1102). Then the final **Red v Blue** in the last week of April, with the automated plays
running as background noise.

## Instructor notes

- **Before the tier:** the staged intrusion scripted per team, with every action written to the red ledger.
- **Common mistakes:** the Wazuh indexer starved of memory; the mirror copying the inside port instead of outside;
  the decoy left reachable from inside (it is a DMZ box: only the outside should see it).
- **Memory:** about 6 to 10 GB (Wazuh, IDS, decoy). This is the tier to check each team's Proxmox box can hold.
- **Hand in:** the runbook and the intrusion report.
