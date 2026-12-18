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

**S2. Install BIND.**

**Goal:** the DNS server program (BIND, its service is called `named`) running on `ns1`.

**Do, in the container's console (Proxmox: click `ns1`, then **Console**, log in as `root` / `chiapet`):**
```
apt update
apt install bind9 bind9-dnsutils
systemctl status named
```
Answer `Y` if `apt` asks. Press `q` to leave the status screen.

**Expect:** the status screen says `active (running)` in green.

**Hint:** BIND keeps everything in `/etc/bind/`. You only touch three files in this tier:

| File | What it holds |
|---|---|
| `/etc/bind/named.conf.options` | how the server behaves (S4) |
| `/etc/bind/named.conf.local` | which zones (domains) this server owns (S3) |
| `/etc/bind/db.{domain}` | the zone file: the records of your domain (S3) |

**S3. Write the zone.**

**Goal:** your server is the boss (authoritative) for your domain: it answers for `ns1`, `www` and the domain itself.

**First, pick the domain with your network owner.** It is the name you register in N2, like `acme.lab`: lower case,
letters and numbers, ending in `.lab`. Write it in the notebook. **Everywhere this guide shows `{domain}`, type your
domain instead** (so `db.{domain}` becomes `db.acme.lab`).

**Do, part 1: tell BIND it owns the domain.**
```
nano /etc/bind/named.conf.local
```
Add these lines at the bottom of the file, then save (Ctrl+O, Enter) and leave (Ctrl+X):
```
zone "{domain}" {
    type primary;
    file "/etc/bind/db.{domain}";
};
```
Every `{`, `}`, `;` and `"` matters. A missing `;` is the most common mistake.

**Do, part 2: write the zone file.**
```
nano /etc/bind/db.{domain}
```
Type this in, save and leave. Change the serial to **today's date plus `01`** (for example `2026121801`):
```
$TTL 300
@       IN  SOA  ns1.{domain}. admin.{domain}. (
                 2026121801  ; serial: raise it on EVERY change
                 3600        ; refresh
                 600         ; retry
                 604800      ; expire
                 300 )       ; how long others remember "no such name"

@       IN  NS   ns1.{domain}.
@       IN  A    192.168.{seat}.80
ns1     IN  A    {dns_public}
www     IN  A    192.168.{seat}.80
```
What the lines mean:
- `$TTL 300`: other servers may remember these answers for 300 seconds (5 minutes).
- `SOA`: the "start of authority". Who is in charge (`ns1.{domain}.`), a contact (`admin.{domain}.` means
  admin@{domain}), and the timers.
- `NS`: the name server for this domain is `ns1`.
- `A`: a name and its address. `@` means the domain itself, so `{domain}` and `www.{domain}` both go to the website.
- Use the **public** addresses (192.168.{seat}.x). This server answers people outside your company.

**Hint:** Watch the dots. A name that ends in a dot (`ns1.{domain}.`) is complete. A name without one (`www`) gets
the domain added to it. Leave the dot off `ns1.{domain}` and BIND reads it as `ns1.{domain}.{domain}`.

**Do, part 3: check both files, then load them.**
```
named-checkconf
named-checkzone {domain} /etc/bind/db.{domain}
systemctl reload named
dig @localhost www.{domain}
```

**Expect:**
- `named-checkconf` prints nothing (nothing means no mistakes).
- `named-checkzone` prints `loaded serial 2026121801` (your serial) and then `OK`.
- In the `dig` answer: `status: NOERROR`, the flags include `aa` (authoritative answer), and the ANSWER SECTION
  shows `www.{domain}. 300 IN A 192.168.{seat}.80`.
- `dig @localhost {domain}` and `dig @localhost ns1.{domain}` answer too.

**If it doesn't work:** `journalctl -u named -n 20` shows BIND's last messages. The error names the file and line
number. Fix that line, run the checks again, and `systemctl reload named`.

**Changing the zone later** (adding a record, fixing an address):
1. `nano /etc/bind/db.{domain}` and make the change.
2. **Raise the serial** by one (`2026121801` becomes `2026121802`).
3. `named-checkzone {domain} /etc/bind/db.{domain}`, then `systemctl reload named`.

Forget the serial, and other servers keep the old answers.

**S4. Answer only for our names.**

**Goal:** the server answers questions about your domain only. It won't look up other names for strangers (no
recursion), and it won't hand anyone the whole list of your records (no zone transfers).

**Do:** replace the options file. Open it:
```
nano /etc/bind/named.conf.options
```
Delete everything in it (hold Ctrl+K until the file is empty), type this in, then save and leave:
```
options {
    directory "/var/cache/bind";

    // Answer only for the zones this server owns.
    recursion no;

    // Never hand out the whole zone.
    allow-transfer { none; };

    listen-on { any; };
    listen-on-v6 { any; };
};
```
Then check it and restart BIND:
```
named-checkconf
systemctl restart named
systemctl status named
```

**Expect:**
- `named-checkconf` prints nothing, and the status says `active (running)`.
- `dig @localhost google.com` shows `status: REFUSED` (and a warning that recursion is not available).
- `dig @localhost {domain} AXFR` prints `; Transfer failed.`
- `dig @localhost www.{domain}` still answers with 192.168.{seat}.80.

**Hint:** Your server doesn't need the internet's root servers (the "root hints"). Root hints are only used to look
up names a server doesn't own, and recursion is off. The container's own lookups (like `apt`) go to the range
resolver, `172.16.11.10`, which you set on the DNS tab in S1.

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
- **Common mistakes:** a missing `;` in `named.conf.local`; a missing trailing dot on `ns1.{domain}.`; private
  10.9.9.x addresses in the zone instead of the public ones; forgetting the SOA serial; TCP 53 left closed; the
  office can't open its own site (N3).
- **No root hints package needed:** the team server is authoritative only (recursion off), so it never uses root
  hints. Recursive DNS for the office comes in Tier 6, through a forwarder to `172.16.11.10`.
- **Memory:** about 0.5 GB.
- **Hand in:** the DNS map and the zone file.
