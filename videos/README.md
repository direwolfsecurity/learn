# Videos

Short animated explainers (60 to 90 seconds) for the [company ladder](../paths/company-ladder/README.md).
Planning only: none of these are made yet.

## Rules for every video

- **One tier per video.** Each video shows a team's network as it is at the **end** of one tier, never a mix.
  A Tier 2 traffic video has no static (1-to-1) NAT and no public web server, because those arrive in Tier 3.
  The state at each tier is in [network-by-tier.md](network-by-tier.md).
- **Concept and state.** Each video explains the idea (VLANs, PAT, rule order...) and shows it on the
  team's own network at that tier, with the real commands from the tier guide.
- **A team seat, not the teacher's demo pod.** Every team has the same inside and DMZ addresses; only the
  outside network changes. The examples use outside network 101 (`192.168.101.0/24`), a seat with a team router.
- **On screen:** the team's firewall, router, Proxmox, Kali and servers. Leave off the teacher-side management
  addresses and server names, and never show a password.
- **Colours:** green means "territory held" and nothing else (our design rule). Don't use green for "up",
  "allowed" or "success".
- **Plain words:** short sentences, one idea at a time. Many students read below grade level and some are
  learning English.

## The series

| # | Video | Tier | Concept | Real config or guide step | Learn pack it pairs with |
|---|---|---|---|---|---|
| 1 | Range map: you are here | 0 | Zones, firewall, router, the path to GREY | [The seat](network-by-tier.md#the-seat); ladder README "The seat" | `netmap-team-network` |
| 2 | VLANs and access ports | 0 | A port joins a VLAN | Eth1/1, Eth1/3-6, Eth1/7-8; Basics `show switch vlan` | `osi-and-tcp-ip` |
| 3 | The trunk | 0 | 802.1Q tags, native VLAN 999 | Eth1/2 trunk; Tier 1 S1 "Check the trunk" | |
| 4 | Inside Proxmox | 1 | A VM's tag puts it on a network | `vmbr1`; Kali `net0` tag 10 (Tier 1 S2) | |
| 5 | Kali joins inside (DHCP) | 1 | DHCP on VLAN 10 | Tier 1 N5 | `pcap-dhcp` |
| 6 | Getting out with PAT | 1 | Many PCs, one public address | Tier 1 N2 and N4; check C3 | NAT and PAT cards (new), `pcap-dns-lookups` |
| 7 | Routing between zones | 2 | Inside reaches the DMZ with no NAT; security levels | Tier 2 S2 "Test the walls" | `netmap-build-dmz`, `pcap-ping-traceroute` |
| 8 | The DMZ and access lists | 2 | Rule order, first match wins | Tier 2 N2 `DMZ_IN`, N3 `OUTSIDE_IN` | Firewalls, NAT and the DMZ cards (new) |
| 9 | Front door locked (scan) | 2 | From outside only ping answers | Tier 2 S3 "Scan yourself"; check C1 | `recon-and-scanning`, `pcap-port-scan`; labs `find-the-service`, `know-your-ports` |
| 10 | How a web server serves a page | 2 | Apache, DocumentRoot, the service user | Tier 2 S1 `www` container | `pcap-tcp-handshake` |
| 11 | Static NAT vs PAT: going public | 3 | 1-to-1 NAT plus one open port | Tier 3 N1 and N2; checks C1 to C3 | "Follow a request through NAT" map (new) |
| 12 | Directory traversal | 3 (Try it) | Walking out of the web root | labs `apache-path-traversal` | `pcap-http-cleartext-login` |
| 13 | Turning a file read into running code | 7 (Try it) | Remote code execution | same lab, last task | |
| 14 | Web apps with a database (LAMP) | 7 | Web + database apps | The specialty servers (Tier 3 is a static site) | |

Videos 12 and 13 show a Practice lab's own private network (Kali `10.13.13.10`, target `10.13.13.50`), not the
team's company. Say so on screen.

Later, one per tier: DNS and zone transfers (4), certificates and HTTPS (5), the domain controller (6),
egress filtering (8), VPN, SNMPv3 and ping off (9), the port mirror to the IDS (10).

## Making a video

1. Pick the tier. Read the tier guide and [network-by-tier.md](network-by-tier.md) for that tier.
2. Take commands and output from a seat that matches the **current** ladder. If a seat was built on an older
   ladder version, change its output to match (network-by-tier.md shows how), and say so in the pull request.
3. Check every address against the tier guide before drawing it.
