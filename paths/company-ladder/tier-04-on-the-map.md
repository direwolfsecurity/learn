# Tier 4: On the map

**Draft.**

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
Do: Ubuntu 24.04, 512 MB, tag 50, static `{dns_ip}`, gateway 10.9.9.254.

**S2. Install BIND by hand.**
Do: `apt install bind9 bind9-dnsutils`.
Expect: `systemctl status named` is running.

**S3. Write the zone.**
Goal: an authoritative zone for `{domain}`.
Do: a zone file with the SOA, `ns1` (→ `{dns_public}`) and `www` (→ 192.168.{seat}.80).
Expect: `named-checkzone {domain} <file>` says OK; `dig @localhost www.{domain}` answers.
Hint: Every time you change the zone, raise the serial number in the SOA. Forget it, and other servers keep the old answers.

**S4. Answer only for our names.**
Goal: no recursion for anyone, no zone transfers for anyone.
Do: in `named.conf.options`: `recursion no;` and `allow-transfer { none; };`.
Expect: `dig @localhost google.com` gets REFUSED; `dig @localhost {domain} AXFR` fails.

### Network owner

**N1. Give DNS a public address.**
Do:
```
object network DMZ-DNS
 host 10.9.9.53
 nat (DMZ,outside) static 192.168.{seat}.53
access-list OUTSIDE_IN extended permit udp any object DMZ-DNS eq domain
access-list OUTSIDE_IN extended permit tcp any object DMZ-DNS eq domain
```
Hint: DNS uses UDP for most questions and TCP for big answers and zone transfers. Leave TCP out, and big answers break.

**N2. Register the domain.**
Goal: the range's DNS sends questions about `{domain}` to your server (delegation).
Do: open a registration ticket with the teacher: domain name and `{dns_public}`. The teacher runs the registrar.
Expect: `dig NS {domain}` from the Kali box shows `ns1.{domain}`.

**N3. Fix the view from the office.**
Goal: office PCs can open `www.{domain}` too.
Tool: DNS doctoring on the static NAT.
Do: add `dns` to the website's NAT line: `nat (DMZ,outside) static 192.168.{seat}.80 dns`.
Expect: from the office Kali, `dig www.{domain}` returns 10.9.9.80 and the site opens.
Hint: Without this, the office gets the public address, and the firewall won't send traffic out and back in on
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

- **Before the tier:** the registrar ready for team delegations; a list of taken domain names.
- **Common mistakes:** forgetting the SOA serial; TCP 53 left closed; the office can't open its own site
  (N3); `named` listening only on localhost.
- **Memory:** about 0.5 GB.
- **Hand in:** the DNS map and the zone file.
