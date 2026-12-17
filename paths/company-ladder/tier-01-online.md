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

> **How you type firewall commands.** You are on the firewall over SSH from the management side. The commands
> below are configuration commands, so you enter configuration mode **once** at the start, do N1 to N5 in that
> mode, and save at the end (N6). To enter it:
>
> ```
> enable
> configure terminal
> ```
>
> Your prompt changes to `hostname(config)#`. That is how you know you are in configuration mode.
>
> If SSH refuses to connect (`no matching key exchange method` and the like), use the old-crypto
> SSH options from the Basics (Tier 0, "SSH to the firewall").

**N1. Know your firewall.**

**Goal:** list the three networks, their addresses and security levels.

**Tool:** `show nameif`, `show interface ip brief`, `show switch vlan` (these are *show* commands; you can run them
from `enable`, you do not need configuration mode).

**Expect:** inside 100, DMZ 50, outside 0, with the addresses in the seat table.

**N2. Point at the ISP.**

**Goal:** a default route to the edge router.

**Do, in configuration mode:**
```
route outside 0.0.0.0 0.0.0.0 192.168.{seat}.254
```

**Expect:** `ping 192.168.{seat}.254` from the firewall gets replies; `show route` shows `S*`.

**N3. Find names.**

**Goal:** the firewall can look up names.

**Do:**
```
dns domain-lookup outside
dns server-group DefaultDNS
 name-server 172.16.11.10
exit
```

**Expect:** `ping check.lab` from the firewall works.

**N4. Share one public address (PAT).**

**Goal:** every office PC reaches the internet through 192.168.{seat}.1.

**Do:**
```
object network INSIDE-NET
 subnet 10.10.10.0 255.255.255.0
 nat (inside,outside) dynamic interface
exit
```

**Expect:** `show xlate` lists translations once a PC browses.

**N5. Hand out addresses (DHCP).**

**Goal:** office PCs get an address, gateway and DNS server without typing anything.

**Do:**
```
dhcpd address 10.10.10.50-10.10.10.79 inside
dhcpd dns 172.16.11.10 interface inside
dhcpd domain pod.lab interface inside
dhcpd enable inside
```

**Expect:** `show dhcpd binding` lists the office PC.

**N6. Leave configuration mode and save.**

**Do:**
```
end
write memory
```

**Expect:** `write memory` prints `[OK]`. The config is now saved and will survive a reboot.

### Server owner

Group assignment: in the individual phase, the two students who will become a pair do S1 to S3 together on their
shared Proxmox, which is cabled to the firewall on their company network. The student whose firewall has no
Proxmox checks it with a laptop on its inside port (it should get a DHCP address and pass S3's pings).

Open your team's Proxmox at [your team's Proxmox]({proxmox_url}) (`https://<your Proxmox>:8006`) and log in. Make
the Kali VM there.

**S1. Check the trunk.**

**Goal:** Proxmox can put a machine on any of the three networks.

**Tool:** Proxmox, the `vmbr1` bridge.

**Expect:** the bridge is VLAN-aware; you can say which tag is inside, DMZ and outside.

**S2. Build the first office PC.**

**Goal:** a Kali box on the inside network that gets its address by DHCP.

**Do:** in Proxmox, clone a VM from the class Kali template. Settings:
- **Template:** the class Kali template (it sets its own CPU, memory and disk).
- **Bridge:** `vmbr1`, **VLAN tag** 10 (the inside network).
- **Network:** leave it on DHCP (Kali's default); the firewall hands out the address.

**Expect:** `ip a` shows an address in .50 to .79; `ip route` shows .254 as the default gateway.

**Hint:** Kali has a desktop, gets its address by DHCP out of the box, and is lighter than a Windows desktop.

**S3. Prove it's online.**

**Do**, from the office PC:
```
ping 10.10.10.254
ping 192.168.{seat}.254
ping check.lab
traceroute check.lab
curl http://check.lab
```

**Expect:** all work; the traceroute's first hop is .254.

**Hint:** When one fails, the first one that fails tells you where to look (904).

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
