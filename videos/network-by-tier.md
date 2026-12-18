# The network at each tier

What a team's seat looks like at the end of each tier of the [company ladder](../paths/company-ladder/README.md).
Videos and diagrams draw from this page. The commands themselves are in the tier guides.
Examples use outside network 101; for another team, change `101`. Matches company ladder **1.2.5** (2026-12-18).

## The seat

The same at every tier.

| Piece | What | Addresses |
|---|---|---|
| Firewall | Cisco Firepower 1010, ASA software | inside VLAN 10 `10.10.10.254/24` (security level 100) · DMZ VLAN 50 `10.9.9.254/24` (50) · outside VLAN 100 `192.168.101.1/24` (0) · a separate management port on the teacher's network |
| Firewall ports | Eth1/1 outside, to the team router · Eth1/2 trunk to the team Proxmox (tags 10, 50, 100; native 999) · Eth1/3-6 inside · Eth1/7-8 DMZ (PoE, spare) | |
| Team router | Cisco 2811, the team's ISP router (the teacher's until Tier 7) | `192.168.101.254/24` toward the firewall · `172.31.101.2/30` up to the edge · one default route |
| Edge router | Cisco 2811, the range's ISP for this side of the room | `172.31.101.1/30` toward the team router |
| Core | Catalyst 3750, the range core | gateway of GREY |
| GREY | The range's pretend internet | resolver `172.16.11.10` · check.lab `172.16.11.30` · mirror.lab `172.16.11.40` · whois.lab `172.16.11.43` |
| Team Proxmox | The team's own server | `vmbr1` on its 2nd network card (`nic1`), cabled straight to firewall Eth1/2, VLAN-aware, no IP on the bridge |

Every team's Proxmox uses `vmbr1` for the firewall trunk:

```
auto vmbr1
iface vmbr1 inet manual
        bridge-ports nic1
        bridge-stp off
        bridge-fd 0
        bridge-vlan-aware yes
        bridge-vids 2-4094
#Uplink to firewall
```

The bridge lets any tag through; the firewall's trunk accepts only 10, 50 and 100 (999 as native). A VM or
container on `vmbr1` must always have a tag.

**The path out (from Tier 1 on):** office PC → firewall inside `.254` → PAT to `192.168.101.1` → team router
`.254` → edge `172.31.101.1` → core → GREY.

## Tier by tier

Each tier keeps everything above it. "Seen from GREY" is what a customer on the internet gets.

| Tier | New on the firewall | New machines | Seen from GREY |
|---|---|---|---|
| 0 Reset | VLANs, ports, addresses, security levels, management, logging. `OUTSIDE_IN permit ip any any`; ping everywhere. No route, DNS, NAT or DHCP. SSH to the firewall needs the old-crypto options (Basics) | none | **Nothing answers.** A ping from GREY reaches `192.168.101.1`, but the reply has no route home until Tier 1. Your router (`.254`, same network) can ping it |
| 1 Online | Default route to `.254`; DNS via `172.16.11.10`; PAT for inside (`INSIDE-NET`); DHCP `10.10.10.50-.79`, DNS `172.16.11.10` | Kali VM: `vmbr1` tag 10, DHCP | The outside address answers ping. Office traffic arrives from `192.168.101.1` |
| 2 Front door | PAT for the DMZ (`DMZ-NET`); `DMZ_IN` (permit ICMP to inside, deny IP to inside, permit to any); `OUTSIDE_IN` becomes `permit icmp any any`; management from inside only | `www` container: Ubuntu 24.04, `vmbr1` tag 50, `10.9.9.80/24`, gateway `.254`, DNS `172.16.11.10`, Apache | **Only ping.** No static NAT, no web rule yet |
| 3 Front page | Static NAT `10.9.9.80` ↔ `192.168.101.80`; `OUTSIDE_IN` allows TCP 80 to it | The company site on `www`. On `www`: `ufw` (deny incoming; 80 from anywhere; 22 from `10.10.10.0/24` only); SSH as a normal admin user with a key; no passwords, no root login | Website at `.80`; SSH not reachable |
| 4 On the map | Static NAT `.53`, TCP and UDP 53 open; `dns` added to the website's NAT line (DNS doctoring) | DNS container `10.9.9.53` (BIND): zone for the team's domain, `www` and `@` → `192.168.101.80`; recursion off, zone transfers off | DNS at `.53` answers only for the team's names |
| 5 Mail and locks | Static NAT `.25`; mail ports; 443 to `.80` | Mail container `10.9.9.25`; HTTPS on the website | Mail, HTTPS |
| 6 Directory | DHCP hands out DNS `10.10.10.10`; one hole, TCP 636 from `.25` to the DC | Domain controller, inside `10.10.10.10` | Nothing new |
| 7 Open for business | Static NAT `.50`, only the specialty's ports | Specialty server `10.9.9.50` | The specialty app |
| 8 Producing | The DMZ's way out narrowed | Miner on the specialty server | Nothing new |
| 9 NOC | SNMPv3; VPN to `.194`; ping from outside off | Monitoring (Zabbix) inside `10.10.10.20`, backups, VPN container `10.9.9.194` | VPN; no more ping |
| 10 SOC | Port mirror to the IDS; decoy at `.23` | Log server (Wazuh) `10.10.10.30`, IDS (Suricata) `10.10.10.31`, decoy (Cowrie) `10.9.9.23` | The decoy |

`.50` is the specialty server (Tier 7). Older seats built on an earlier ladder have their web box at `10.9.9.50`:
never draw the website at `.50`.

## Firewall output at Tier 2 and Tier 3

Taken from a real team firewall, changed to the current ladder.

**Leave out** every line that names `nlp_int_tap` (in `show nat` and `show xlate`). That is the firewall's
own plumbing for SSH to the box itself, not traffic through it.

`show switch vlan` (every tier):
```
10   inside    Ethernet1/2, Ethernet1/3, Ethernet1/4, Ethernet1/5, Ethernet1/6
50   DMZ       Ethernet1/2, Ethernet1/7, Ethernet1/8
100  outside   Ethernet1/1, Ethernet1/2
999  -         Ethernet1/2
```
Eth1/2 is in every VLAN because it is the trunk. Eth1/3 to 1/8 are down: every machine is on Proxmox.

**Tier 2.** `show access-list`:
```
access-list OUTSIDE_IN line 1 extended permit icmp any any
access-list DMZ_IN line 1 extended permit icmp object DMZ-NET object INSIDE-NET
access-list DMZ_IN line 2 extended deny ip object DMZ-NET object INSIDE-NET
access-list DMZ_IN line 3 extended permit ip object DMZ-NET any
```
`show nat`, Auto NAT section:
```
1 (DMZ) to (outside) source dynamic DMZ-NET interface
2 (inside) to (outside) source dynamic INSIDE-NET interface
```
While Kali browses check.lab, `show xlate` has lines like
`TCP PAT from inside:10.10.10.5x/<port> to outside:192.168.101.1/<port>`. Kali browsing `http://10.9.9.80`
shows in `show conn` but never in `show xlate`: inside to DMZ is not translated.

**Tier 3** adds:
```
1 (DMZ) to (outside) source static DMZ-WWW 192.168.101.80
access-list OUTSIDE_IN line 2 extended permit tcp any object DMZ-WWW eq www
```
and in `show xlate`: `NAT from DMZ:10.9.9.80 to outside:192.168.101.80`, flag `s` (static).

**Tier 4** changes the website's NAT line to `nat (DMZ,outside) static 192.168.101.80 dns`, and adds a static
NAT for `10.9.9.53` ↔ `192.168.101.53` with TCP and UDP 53 allowed in `OUTSIDE_IN`.
