# Tier 1: Online

Written against a seat's real Firepower config (FPR-1010, ASA 9.20).

| | |
|---|---|
| **Phase** | Individual (each student on their own Firepower). The server owner steps are a pair group assignment on the pair's shared Proxmox |
| **Comes after** | Tier 0 and the Basics |
| **Unlocks** | Tier 2 |
| **Time** | 1 to 2 days of training, 2 days of building |
| **CIP 11.0901** | 402, 501, 503, 504, 510, 701, 901, 906 |
| **NOCTI 8148 written** | Competencies 27, 36, 38, 39, 51, 58, 62 (33 of 200 items) |

## The story

> Day one. The office has a firewall and a server rack, and nothing works. The boss wants to read email
> by lunch. Get the office on the internet.

## What the team can show at the end

- The firewall reaches the ISP and finds names.
- An office PC gets its address automatically and reaches the internet through one public address.

## Learn first

| Pack | Type | Status |
|---|---|---|
| `ip-addressing` IP addressing and subnetting | Cards | exists |
| `pcap-dhcp` Read a capture: DHCP | PCAP | exists |
| `pcap-dns-lookups` Read a capture: DNS lookups | PCAP | exists |
| `pcap-ping-traceroute` Read a capture: ping and traceroute | PCAP | exists |
| `packets-arp` Build it: ARP replies | Packets | exists |
| `netmap-home-network` Read a map: a home network | Map | exists |
| **NAT and PAT: one public address for the whole office** | Cards | **new** (shared with Tier 2) |

## Try it (optional)

| Lab | Status |
|---|---|
| `linux-first-steps` Get your bearings on Linux | exists |

## Build

### Network owner

**N1. Know your firewall.**
Goal: list the three networks, their addresses and security levels.
Tool: `show nameif`, `show interface ip brief`, `show switch vlan`.
Expect: inside 100, DMZ 50, outside 0, with the addresses in the seat table.

**N2. Point at the ISP.**
Goal: a default route to the edge router.
Do: `route outside 0.0.0.0 0.0.0.0 192.168.{seat}.254`
Expect: `ping 192.168.{seat}.254` from the firewall gets replies; `show route` shows `S*`.

**N3. Find names.**
Goal: the firewall can look up names.
Do: `dns domain-lookup outside`, then a `dns server-group DefaultDNS` with `name-server {resolver}`.
Expect: `ping check.lab` from the firewall works.

**N4. Share one public address (PAT).**
Goal: every office PC reaches the internet through 192.168.{seat}.1.
Do:
```
object network INSIDE-NET
 subnet 10.10.10.0 255.255.255.0
 nat (inside,outside) dynamic interface
```
Expect: `show xlate` lists translations once a PC browses.

**N5. Hand out addresses (DHCP).**
Goal: office PCs get an address, gateway and DNS server without typing anything.
Do:
```
dhcpd address 10.10.10.50-10.10.10.79 inside
dhcpd dns {resolver} interface inside
dhcpd domain pod.lab interface inside
dhcpd enable inside
```
Expect: `show dhcpd binding` lists the office PC.
Hint: In Tier 6 the domain controller (.10) becomes the office's DNS server, and later its DHCP server too.

**N6. Save.** `write memory`

### Server owner

Group assignment: in the individual phase, the two students who will become a pair do S1 to S3 together on their
shared Proxmox, which is cabled to the firewall on their company network. The student whose firewall has no
Proxmox checks it with a laptop on its inside port (it should get a DHCP address and pass S3's pings).

**S1. Check the trunk.**
Goal: Proxmox can put a machine on any of the three networks.
Tool: Proxmox, the `vmbr{seat}` bridge.
Expect: the bridge is VLAN-aware; you can say which tag is inside, DMZ and outside.

**S2. Build the first office PC.**
Goal: a Kali box on the inside network that gets its address by DHCP.
Do: a Kali VM from the class template, bridge `vmbr{seat}`, VLAN tag 10, network set to DHCP (Kali's default).
Expect: `ip a` shows an address in .50 to .79; `ip route` shows .254 as the default gateway.
Hint: Kali has a desktop, gets its address by DHCP out of the box, and is lighter than a Windows desktop.
It is also the team's scanner from Tier 3 on.

**S3. Prove it's online.**
Do: `ping 10.10.10.254`, `ping 192.168.{seat}.254`, `ping check.lab`, `traceroute check.lab`, `curl http://check.lab`.
Expect: all work; the traceroute's first hop is .254.
Hint: When one fails, the first one that fails tells you where to look (904).

### Both

**B1. The address plan.** Write the team's address plan in the notebook: three networks, what's at each
address, and what's coming (the table in the ladder's README) (802).

## Check

| # | Check | How |
|---|---|---|
| C1 | The firewall reaches the ISP and finds names | Over SSH from the management side: `ping 192.168.{seat}.254` and `ping check.lab` |
| C2 | An office PC got its address by DHCP | `show dhcpd binding` has at least one lease |
| C3 | The office is online through PAT | From the office PC (guest agent): `curl check.lab/whoami`, and check.lab sees the request come from **192.168.{seat}.1** |
| C4 | Ping works out and back | From the office PC: `ping check.lab` |

C3 is the important one: check.lab seeing `.1` proves PAT, not just "something got out".

**All pass:** "The office is online." The tile lights up; save point `tier-1`.

## Consequences

None yet. Red cell's hourly scan of 192.168.{seat}.1 starts here, so the firewall's logs fill with real noise from day one.

## Instructor notes

- **Source:** based on the teacher-account planning draft (labs branch `fervent-babbage-v60hqk`).
- **Common mistakes:** the route points at `.1` (the firewall itself) instead of `.254`; `dns domain-lookup`
  on the wrong interface; the Kali VM left on the default bridge with no VLAN tag.
- **Memory:** about 2 GB (the Kali VM).
- **Hand in:** the address plan and `show route` / `show xlate` output.
