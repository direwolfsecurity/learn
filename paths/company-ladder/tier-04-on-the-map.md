# Tier 4: On the map

| | |
|---|---|
| **Phase** | Battle buddy |
| **Comes after** | Tier 3 |
| **Unlocks** | Tier 5 |
| **Time** | 1 to 2 days of training, 2 days of building |
| **CIP 11.0901** | 501, 502, 503, 803, 907 |

## The story

> A customer asked for our website and the boss read out "192.168..." over the phone. Never again.
> The company needs its own name on the internet, and it has to be ours: nobody else answers for it.

## What the team can show at the end

- `team.lab` (the team's own domain) resolves from anywhere on the range.
- `www.team.lab` opens the company website, from outside and from the office.
- The company's DNS server answers only for its own names, and won't hand its whole zone to strangers.

## Learn first

| Pack | Type | Status |
|---|---|---|
| `pcap-dns-lookups` Read a capture: DNS lookups | PCAP | exists |
| `packets-dns` Build it: DNS answers | Packets | exists |
| **DNS: records, zones and delegation** | Cards | **new** (A, NS, SOA, MX, CNAME, PTR, TTL; authoritative vs. recursive) |
| **Read a capture: a zone transfer** | PCAP | **new** |

## Try it (optional)

| Lab | Status | What |
|---|---|---|
| **Run a DNS server** | **new** | Throwaway Linux box: install BIND, serve a zone, query it with `dig` |

## Build

| Placeholder | Address |
|---|---|
| `{dns_ip}` | 10.9.9.53 |
| `{dns_public}` | 192.168.{seat}.53 |
| `{domain}` | the team's domain, such as `acme.lab` |

### Server owner

**S1. Make the container.**

**Goal:** a Linux container for DNS, on the DMZ network.

**Do:** in [your team's Proxmox]({proxmox_url}) (`https://<your Proxmox>:8006`), **Create CT**:
- **Hostname** `ns1`, **password** `chiapet`, **template** Ubuntu 24.04, **unprivileged**.
- **CPU** 1 core, **memory** 512 MB, **disk** 8 GB.
- **Bridge** `vmbr1`, **VLAN tag** `50`; **IPv4** static `{dns_ip}/24` (type the `/24`), **gateway** `10.9.9.254`.
- **DNS** tab (last screen): **DNS server** `172.16.11.10`.

**Expect:** the container starts and `ping 10.9.9.254` gets replies.

**S2. Install BIND by hand.**

**Do, in the container's console:** `apt update`, then `apt install bind9 bind9-dnsutils`.

**Expect:** `systemctl status named` is running.

**S3. Write the zone.**

**Goal:** an authoritative zone for `{domain}`.

**Do:** a zone file with the SOA, `ns1` (→ `{dns_public}`) and `www` (→ 192.168.{seat}.80).

**Expect:** `named-checkzone {domain} <file>` says OK; `dig @localhost www.{domain}` answers.

**Hint:** Every time you change the zone, raise the serial number in the SOA. Forget it, and other servers keep the old answers.

**S4. Answer only for our names.**

**Goal:** no recursion for anyone, no zone transfers for anyone.

**Do:** in `named.conf.options`: `recursion no;` and `allow-transfer { none; };`.

**Expect:** `dig @localhost google.com` gets REFUSED; `dig @localhost {domain} AXFR` fails.

### Network owner

**N1. Give DNS a public address.**

**Do:**
```
object network DMZ-DNS
 host 10.9.9.53
 nat (DMZ,outside) static 192.168.{seat}.53
access-list OUTSIDE_IN extended permit udp any object DMZ-DNS eq domain
access-list OUTSIDE_IN extended permit tcp any object DMZ-DNS eq domain
```

**Hint:** DNS uses UDP for most questions and TCP for big answers and zone transfers. Leave TCP out, and big answers break.

**N2. Register the domain.**

**Goal:** the range's DNS sends questions about `{domain}` to your server (delegation).

**Tool:** Firefox on the office Kali box, the range registrar at `http://nic.lab/` (type the `http://`).

**Do:** search for your name; pick **my own name servers**; name server `ns1.{domain}` with address `{dns_public}`
(the glue). Write the **management code** in the notebook: it is shown once, and you need it to change or delete
the domain.

**Expect:** within a minute, `dig NS {domain}` from the Kali box shows `ns1.{domain}`.

**Hint:** Taken names are first come, first served. If `dig` says NXDOMAIN, wait 5 minutes: the resolver remembers
"no such name" from before you registered. Kali must use the range DNS that DHCP gave it, or `nic.lab` won't open.

**N3. Fix the view from the office.**

**Goal:** office PCs can open `www.{domain}` too.

**Tool:** DNS doctoring on the static NAT.

**Do:** add `dns` to the website's NAT line: `nat (DMZ,outside) static 192.168.{seat}.80 dns`.

**Expect:** from the office Kali, `dig www.{domain}` returns 10.9.9.80 and the site opens.

**Hint:** Without this, the office gets the public address, and the firewall won't send traffic out and back in on
the same interface. The `dns` keyword makes the firewall rewrite the answer on its way in.

**N4. Save.** `write memory`

### Both

**B1. The DNS map.** In the notebook: every record, what it points at, and who asks for it (803).

## Check

| # | Check | How |
|---|---|---|
| C1 | The domain is delegated | check.lab: `dig NS {domain}` through the range resolver returns the team's server |
| C2 | The website has a name | check.lab fetches `http://www.{domain}/` by name and finds the team's marker |
| C3 | No open resolver | `dig @{dns_public} example.com` from GREY is refused |
| C4 | No zone transfer | `dig @{dns_public} {domain} AXFR` from GREY fails |
| C5 | Only DNS is open on .53 | TCP scan of `{dns_public}` finds 53 only |

**All pass:** "We're on the map." The tile shows the company's name; save point `tier-4`. DNS joins the scored services.

## Consequences (red cell)

| Attack | Runs | Hits when | Ticket |
|---|---|---|---|
| Zone transfer request | daily | the zone comes back | Turn transfers off; say what an attacker learned from the zone |
| Open-resolver test | daily | the server answers for other domains | Turn recursion off; explain why open resolvers are used in DDoS attacks |
| Subdomain guessing (`dev`, `test`, `admin`...) | weekly | a forgotten record answers | Remove it or explain it |

## Instructor notes

- **Before the tier:** the registrar open (`http://nic.lab/`, admin page `/admin/`, password in `/root/registrar-admin.txt` on root-a); `.lab` among its TLDs. Lost management code: reset it on the admin page. The admin page is plain HTTP, so a sniffed admin password is a fair red-cell find.
- **Common mistakes:** forgetting the SOA serial; TCP 53 left closed; the office can't open its own site
  (N3); `named` listening only on localhost.
- **Memory:** about 0.5 GB.
- **Hand in:** the DNS map and the zone file.
