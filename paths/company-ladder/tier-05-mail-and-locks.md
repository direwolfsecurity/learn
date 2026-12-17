# Tier 5: Mail and locks

| | |
|---|---|
| **Phase** | Battle buddy |
| **Comes after** | Tier 4 (mail needs an MX record) |
| **Unlocks** | Tier 6 |
| **Time** | 2 days of training, 3 days of building |
| **CIP 11.0901** | 501, 502, 1003, 1004, 1005, 1104 |

## The story

> Customers are emailing the boss's personal account, and last week the boss logged in to our website admin
> page over plain HTTP from a coffee shop. Get the company its own mail, and lock everything that carries a password.

## What the team can show at the end

- Mail to and from other teams' domains works.
- The website answers on HTTPS with a certificate the range trusts, and HTTP sends visitors to HTTPS.
- Nobody can read a password on the wire: mail logins happen only over TLS.
- The mail server relays only the company's own mail.

## Learn first

| Pack | Type | Status |
|---|---|---|
| `pcap-http-cleartext-login` Read a capture: a password over plain HTTP | PCAP | exists |
| `pcap-ftp-login` Read a capture: an FTP login | PCAP | exists |
| **Certificates and TLS: who vouches for whom** | Cards | **new** (CA, chain, SAN, expiry, ACME) |
| **Mail: SMTP, IMAP, MX, SPF, open relays** | Cards | **new** |
| **Read a capture: an SMTP conversation** | PCAP | **new** |

## Try it (optional)

| Lab | Status | What |
|---|---|---|
| **Sniff a login** | **new** | Capture a plain-text mail login on a throwaway server, then turn on TLS and capture again |

## Build

| Placeholder | Address |
|---|---|
| `{mail_ip}` | 10.9.9.25 |
| `{mail_public}` | 192.168.{seat}.25 |

### Server owner

**S1. Make the container.**

**Goal:** a Linux container for mail, on the DMZ network.

**Do:** in [your team's Proxmox]({proxmox_url}) (`https://<your Proxmox>:8006`), **Create CT**:
- **Hostname** `mail`, **password** `chiapet`, **template** Ubuntu 24.04, **unprivileged**.
- **CPU** 1 core, **memory** 1 GB, **disk** 8 GB.
- **Bridge** `vmbr1`, **VLAN tag** `50`; **IPv4** static `{mail_ip}/24` (type the `/24`), **gateway** `10.9.9.254`.
- **DNS** tab (last screen): **DNS server** `172.16.11.10`.

**S2. Install mail by hand.**

**Goal:** Postfix receives and sends mail for `{domain}`; Dovecot lets staff read it.

**Do:**
```
apt install postfix dovecot-imapd
```
Choose Postfix type **Internet Site** and mail name `{domain}`. Then make mailboxes for `boss` and two staff from the website.

**Expect:** `swaks --to boss@{domain} --server localhost` delivers; the message is in the mailbox.

**S3. Get certificates.**

**Goal:** certificates for `www.{domain}` and `mail.{domain}` from the range CA.

**Tool:** `certbot` with the range's ACME server (`https://ca.lab/acme/acme/directory`).

**Expect:** `openssl s_client -connect localhost:443` shows a chain that ends at the range root.

**Hint:** Install the range root on your Kali box first (http://ca.lab/), or your own browser won't trust your own site.

**S4. HTTPS on the website.**

**Do:** on the web container, `a2enmod ssl`, a 443 site with the certificate, and HTTP redirecting to HTTPS.

**Expect:** `curl -I http://www.{domain}` shows a 301 to `https://`.

**S5. TLS for mail, and no plain-text logins.**

**Do:** STARTTLS in Postfix with the mail certificate; Dovecot with `ssl = required` and `disable_plaintext_auth = yes`;
submission on 587 needs a login.

**Expect:** an IMAP login on 143 without TLS is refused; IMAPS on 993 works.

### Network owner

**N1. Publish mail.** Static NAT 10.9.9.25 ↔ 192.168.{seat}.25; allow TCP 25, 587 and 993 to it.

**N2. Publish HTTPS.** Allow TCP 443 to the website alongside 80.

**N3. DNS records.** Add `mail` (A), an `MX` for `{domain}` and an SPF record (`v=spf1 ip4:192.168.{seat}.25 -all`), then raise the serial.

**N4. Save.** `write memory`

### Both

**B1. Mail another team.** Send a message to another team's `boss@`, get a reply, and paste the full headers into the notebook. Mark each hop.

## Check

| # | Check | How |
|---|---|---|
| C1 | Mail arrives | check.lab sends to `boss@{domain}` and reads it back over IMAPS with a check account |
| C2 | Not an open relay | check.lab tries to relay to another domain through `{mail_public}`; refused |
| C3 | HTTPS with a range certificate | `https://www.{domain}` from GREY: valid chain to the range root, name matches |
| C4 | HTTP redirects | `http://www.{domain}` returns 301 to HTTPS |
| C5 | No plain-text logins | IMAP on 143 without TLS refuses `LOGIN` (or 143 is closed) |

**All pass:** "Mail is in, the locks are on." Save point `tier-5`. Mail joins the scored services; the website's checks move to HTTPS.

## Consequences (red cell)

| Attack | Runs | Hits when | Ticket |
|---|---|---|---|
| Open-relay test | daily | the server relays | Close the relay; show `mynetworks` |
| Spoofed mail "from" `boss@{domain}`, sent from outside | weekly | it lands in a staff inbox | Make the server reject it; explain SPF |
| Sniff for plain-text logins on 110, 143 and 80 | daily | a login crosses in clear | Turn it off; show a capture proving it's encrypted |
| Certificate check | daily | a certificate is expired or names the wrong host | Renew it; set up automatic renewal |

## Instructor notes

- **Before the tier:** the range CA issuing to team names; teams have the range root.
- **Common mistakes:** the MX points at an IP instead of a name; `mynetworks` includes everything; the website
  certificate requested before the DNS name resolves; 587 open without authentication.
- **Memory:** about 1 GB.
- **Hand in:** the marked-up mail headers and a before/after capture of a login.
