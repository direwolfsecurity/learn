# Videos

Short animated explainers (60 to 90 seconds) for the [company ladder](../paths/company-ladder/README.md).
Planning only: none of these are made yet. Matches company ladder **1.2.5** (2026-12-18). When the ladder changes, check this list and [network-by-tier.md](network-by-tier.md).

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
| 4 | SSH to your firewall | 0 | Old network gear speaks old SSH crypto; turn it on for that device only | Tier 0 Basics "SSH to the firewall" (the `ssh -o ...` line and the `~/.ssh/config` block) | `ports-and-services` |
| 5 | Inside Proxmox | 1 | A VM's tag puts it on a network | `vmbr1`; Kali `net0` tag 10 (Tier 1 S2) | |
| 6 | Kali joins inside (DHCP) | 1 | DHCP on VLAN 10 | Tier 1 N5 | `pcap-dhcp` |
| 7 | Getting out with PAT | 1 | Many PCs, one public address | Tier 1 N2 and N4; check C3 | NAT and PAT cards (new), `pcap-dns-lookups` |
| 8 | Routing between zones | 2 | Inside reaches the DMZ with no NAT; security levels | Tier 2 S2 "Test the walls" | `netmap-build-dmz`, `pcap-ping-traceroute` |
| 9 | The DMZ and access lists | 2 | Rule order, first match wins | Tier 2 N2 `DMZ_IN`, N3 `OUTSIDE_IN` | Firewalls, NAT and the DMZ cards (new) |
| 10 | Front door locked (scan) | 2 | From outside only ping answers | Tier 2 S3 "Scan yourself"; check C1 | `recon-and-scanning`, `pcap-port-scan`; labs `find-the-service`, `know-your-ports` |
| 11 | How a web server serves a page | 2 | Apache, DocumentRoot, the service user | Tier 2 S1 `www` container | `pcap-tcp-handshake` |
| 12 | Static NAT vs PAT: going public | 3 | 1-to-1 NAT plus one open port | Tier 3 N1 and N2; checks C1 to C3 | "Follow a request through NAT" map (new) |
| 13 | Two firewalls in a row | 3 | The Firepower guards the network, `ufw` guards the server; a packet must pass both | Tier 3 S5 part 3 (`ufw default deny incoming`, 80 from anywhere, 22 from `10.10.10.0/24` only) | Firewalls, NAT and the DMZ cards (new) |
| 14 | SSH keys, not passwords | 3 | A key pair; a normal admin user with `sudo`; root can't log in | Tier 3 S5 parts 1, 2 and 4 (`ssh-keygen -t ed25519`, `adduser webadmin`, `PasswordAuthentication no`, `PermitRootLogin no`) | Secure or not? cards (new) |
| 15 | Directory traversal | 3 (Try it) | Walking out of the web root | labs `apache-path-traversal` | `pcap-http-cleartext-login` |
| 16 | A name for the company: DNS | 4 | A zone file, its records, and who answers for the name | Tier 4 S2 and S3 (BIND, `named.conf.local`, the zone file: SOA, NS, A; serial) and N1 (static NAT `.53`) | `pcap-dns-lookups`, `packets-dns` |
| 17 | Same name, two answers (DNS doctoring) | 4 | Why the office gets `10.9.9.80` and the internet gets `192.168.{seat}.80` | Tier 4 N3 (`nat (DMZ,outside) static 192.168.{seat}.80 dns`) | |
| 18 | Don't give the map away | 4 | Open resolvers and zone transfers | Tier 4 S4 (`recursion no;`, `allow-transfer { none; };`); red play "zone transfer and open-resolver tests" | `recon-and-scanning` |
| 19 | Turning a file read into running code | 7 (Try it) | Remote code execution | `apache-path-traversal`, last task | |
| 20 | Web apps with a database (LAMP) | 7 | Web + database apps | The specialty servers (Tier 3 is a static site) | |

Videos 15 and 19 show a Practice lab's own private network (Kali `10.13.13.10`, target `10.13.13.50`), not the
team's company. Say so on screen.

Later, one per tier: certificates and HTTPS (5), the domain controller (6),
egress filtering (8), VPN, SNMPv3 and ping off (9), the port mirror to the IDS (10).

## Making a video

1. Pick the tier. Read the tier guide and [network-by-tier.md](network-by-tier.md) for that tier.
2. Take commands and output from a seat that matches the **current** ladder. If a seat was built on an older
   ladder version, change its output to match (network-by-tier.md shows how), and say so in the pull request.
3. Check every address against the tier guide before drawing it.
