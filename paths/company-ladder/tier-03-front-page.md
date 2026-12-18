# Tier 3: Front page

A static company website at .80. A store or a populated e-commerce site can come back as a specialty (Tier 7).

| | |
|---|---|
| **Phase** | Battle buddy (pairs). First tier as a pair: the partner's firewall goes off the network |
| **Comes after** | Tier 2 |
| **Unlocks** | Tier 4 |
| **Time** | About 2 days of training, then 2 to 3 days of building |
| **CIP 11.0901** | 402, 501, 502, 504, 510, 607, 1001, 1002, 1005 |
| **NOCTI 8148 written** | Competencies 27, 36, 37, 39, 49, 63, 64, 65 (28 of 200 items) |

## The story

> You two just went into business together. Customers can't find a company that isn't online. The boss
> wants a real website this week: the company name, what you do, who works here and how to reach you.
> "Put it where customers can see it, but if it gets hacked, the hacker must not land in our office."

That last sentence is the lesson: **the DMZ.**

## What the team can show at the end

- The company website runs in a container in the team's DMZ.
- A customer on the "internet" (GREY) can open it. Nothing else on the server can be reached from outside.
- The web server cannot start a connection to the office.
- Both students can explain, with the config in front of them, how a request gets from GREY to the web server and back.

## Pair-up (before the build)

The company stays on the company network's firewall, the one with the pair's Proxmox. The partner's firewall is
powered down and taken off the network. The team renames its company in the notebook and on the tile card.

## Learn first

| Order | Pack | Type | Status | Why it's here |
|---|---|---|---|---|
| 1 | `ports-and-services` / `service-ports` | Cards | exists | 80, 443, 22 and what they are |
| 2 | `osi-and-tcp-ip` OSI and TCP/IP layers | Cards | exists | Which layer NAT and a firewall rule work at |
| 3 | `pcap-tcp-handshake` Read a capture: the TCP handshake | PCAP | exists | What "port 80 is open" looks like on the wire |
| 4 | `pcap-http-cleartext-login` Read a capture: a password over plain HTTP | PCAP | exists | Why HTTP alone is not enough (sets up Tier 5) |
| 5 | `netmap-build-dmz` Build it: small office with a DMZ | Map | exists | Where the web server goes, and why |
| 6 | **Firewalls, NAT and the DMZ** | Cards | **new** | Static NAT vs. PAT, security levels, rule order, stateful vs. stateless (1002) |
| 7 | **Read a map: follow a request through NAT** | Map | **new** | Outside address to inside address and back, at each hop |

## Try it (optional)

| Lab | Status | What |
|---|---|---|
| **Stand up a web server** | **new** | Throwaway Linux box: install Apache, change the page, check it with `curl`, read `access.log` |
| `apache-path-traversal` Walk out of the web root | exists | After the build: a preview of what red cell will try against an old web server |

No Practice lab for the Firepower part: ForgeRange has no ASA. The team's own firewall has the `tier-2` save point,
so trying on it is safe.

## Build

| Placeholder | Address |
|---|---|
| `{web_ip}` | 10.9.9.80 |
| `{web_public}` | 192.168.{seat}.80 |
| `{inside_net}` | 10.10.10.0/24 |
| `{team}` | the team's company name |

### Server owner

**S1. Use the web box you built in Tier 2.**

**Goal:** the company's web box, already on the DMZ at `{web_ip}`, up and ready. You built this container in Tier 2
(hostname `www`); you do not make a new one and you do not remove it.

**Do:** open [your team's Proxmox]({proxmox_url}) (`https://<your Proxmox>:8006`), start the `www` container if it is
not running, and open its console. Confirm its settings:
- **Bridge** `vmbr1`, **VLAN tag** `50`; **IPv4** `{web_ip}/24`, **gateway** `10.9.9.254`; **DNS server** `172.16.11.10`.

**Expect:** `ping 10.9.9.254` from the container gets replies.

**Hint:** If you skipped Tier 2 or the box is gone, make it now with Create CT and those exact settings (Ubuntu 24.04
template, unprivileged, 1 CPU, 512 MB memory, 8 GB disk, password `chiapet`).

**S2. Install the web server by hand.**

**Goal:** Apache installed and running.

**Tool:** `apt` from the range's Ubuntu mirror (`mirror.lab`); `systemctl`.

**Do, in the container's console (one line at a time). `curl` is not in a stock Ubuntu container, so install it too:**
```
apt update
apt install apache2 curl
systemctl status apache2
curl -s localhost
```

**Expect:** `systemctl status apache2` shows `active (running)`; `curl -s localhost` returns Apache's default page.

**Hint:** If `apt update` fails, check the container's DNS (`172.16.11.10`) and that the DMZ rules let it reach the mirror.

**S3. Install the site starter.**

**Goal:** the company site template in place, from the range's own package server.

**Tool:** `apt`. (Containers log in as `root`, so there is no `sudo`.)

**Do, in order:**
```
curl -fsSO http://mirror.lab/direwolf/setup.sh
sh setup.sh
apt install dw-site-starter
dw-register
```
What each line does:
- `curl ... setup.sh` then `sh setup.sh` — add the range's own package repository (the one that holds `dw-site-starter`).
- `apt install dw-site-starter` — install the starter site. It pulls in `direwolf-register`, which provides the `dw-register` command.
- `dw-register` — register this box with the range. There is no code to type: the range works out your team from the box's network.

**Expect:** `curl -s localhost` shows the starter page, and `curl -s localhost | grep "Site code"` shows your team's code.

**Hint:** Apache's files live in `/var/www/html`. Keep the "Site code" line in the footer: the range's checker looks for it.
If you lose it, `dw-site-starter marker` puts it back.

**S4. Make it the company's site.**

**Goal:** a front page with the company name, what it does, a staff page and a contact page.

**Do:** edit the pages in `/var/www/html`. Use made-up staff names (never real people).

**Expect:** `curl -s localhost | grep "{team}"` finds the company name.

**Hint:** Whatever you publish, red cell can read too. Staff names on a public page help an attacker guess logins (you
will see why when the company gets real user accounts).

**S5. Lock the server down.**

**Goal:** only the web port is open to the world; admin login (SSH) only from the office (`{inside_net}`), as a
normal user with a key instead of a password. Root cannot log in over SSH at all.

**Tool:** `ufw` (Ubuntu's host firewall, installed from `mirror.lab`); `ssh-keygen` on the Kali box; `adduser`
and `sudo`; `sshd`.

Do the steps in this order. If you turn the firewall on before the SSH rule is in, or turn passwords off before
your key works, you lock yourself out. The Proxmox console always still works.

**Do, part 1: make a key on the Kali box (inside the office) and copy the public half.**
```
ssh-keygen -t ed25519
cat ~/.ssh/id_ed25519.pub
```
Press Enter three times at the questions. Copy the one line that `cat` prints (it starts with `ssh-ed25519`).

**Do, part 2: in the `www` container's console, make an admin user and put the key on it.**

Root cannot log in over SSH (a good default, and these containers keep it off), so make a normal admin user
and give it `sudo`:
```
apt install openssh-server
adduser webadmin
usermod -aG sudo webadmin
```
`adduser` asks for a password (pick one you will remember; `sudo` asks for it later) and then some name
questions you can skip by pressing Enter. You can use any name in place of `webadmin`, as long as you use the
same name everywhere below.

Now put the public key on that user:
```
install -d -o webadmin -g webadmin -m 700 /home/webadmin/.ssh
nano /home/webadmin/.ssh/authorized_keys
chown webadmin:webadmin /home/webadmin/.ssh/authorized_keys
chmod 600 /home/webadmin/.ssh/authorized_keys
```
In `nano`, paste the line from part 1, then save with Ctrl+O, Enter, and leave with Ctrl+X.

**Check from Kali:** `ssh webadmin@{web_ip}` logs in **without asking for a password**. Then `sudo whoami`
prints `root` after you type the user's password. Type `exit` to come back. Do not go on until this works.

**Do, part 3: in the container's console, install the firewall and add the two rules, then turn it on.**
```
apt install ufw
ufw default deny incoming
ufw default allow outgoing
ufw allow 80/tcp
ufw allow from {inside_net} to any port 22 proto tcp
ufw enable
ufw status verbose
```
`ufw enable` asks "Proceed with operation (y|n)?": type `y`.

**Do, part 4: turn off SSH password login and keep root out.**
```
nano /etc/ssh/sshd_config.d/10-lockdown.conf
```
Put these three lines in the file, then save and leave:
```
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
```
Then check the setting and restart SSH:
```
sshd -t
systemctl restart ssh
```
`sshd -t` prints nothing when the file is right.

**Expect:**
- `ufw status verbose` shows `Status: active`, `Default: deny (incoming), allow (outgoing)`, and these rules:
  `80/tcp ALLOW IN Anywhere`, `22/tcp ALLOW IN {inside_net}`, and `80/tcp (v6) ALLOW IN Anywhere (v6)`.
- From Kali, `ssh webadmin@{web_ip}` still logs in with the key, and `sudo whoami` prints `root`.
- From Kali, `ssh root@{web_ip}` is refused, and so is `ssh -o PubkeyAuthentication=no webadmin@{web_ip}`
  (`Permission denied (publickey)`).
- The range check of your website still passes (ufw lets ping through, so all four levels can still pass).

**Changing the rules later.** Every change is one command in the container's console:

| To | Type |
|---|---|
| See the rules with numbers | `ufw status numbered` |
| Add a rule | `ufw allow 443/tcp` (or `ufw allow from 10.10.10.0/24 to any port 22 proto tcp`) |
| Delete a rule | `ufw status numbered`, then `ufw delete 3` (the number from the list) and `y` |
| Change a rule | delete it, then add the new one |
| Block an address | `ufw insert 1 deny from 192.168.120.5` (rule 1 is checked first) |
| See what it blocks | `ufw logging on`, then `tail -f /var/log/ufw.log` |
| Turn it off (for a test) | `ufw disable`; on again with `ufw enable` |
| Start over | `ufw reset` (removes every rule and turns it off) |

**Hint:** After a `ufw delete`, the numbers of the rules below it move up, so list them again before the next delete.
If `ufw enable` fails inside the container, tell your teacher: some container setups don't allow a host firewall.

### Network owner

**N1. Give the site a public address.**

**Goal:** customers reach `{web_public}`; the firewall sends them to `{web_ip}`.

**Do:**
```
object network DMZ-WWW
 host 10.9.9.80
 nat (DMZ,outside) static 192.168.{seat}.80
```

**Expect:** `show nat` lists the static rule; `show xlate` shows it once traffic arrives. The firewall answers ARP
for `.80` on the outside, so the edge router can find it.

**N2. Let customers in, to port 80 only.**

**Do:**
```
access-list OUTSIDE_IN extended permit tcp any object DMZ-WWW eq www
```

**Expect:** `show access-list OUTSIDE_IN` shows hit counts going up when someone opens the site.

**Hint:** Since ASA 8.3 the rule names the **real** (DMZ) address, not the public one. This is the most common mistake.

**Hint:** Interface names are case-sensitive. Ours is `DMZ`, so `nat (dmz,outside)` fails.

**N3. Check the DMZ walls still hold.**

**Goal:** the web server cannot start a connection to `{inside_net}`, but can reach the mirror.

**Expect:** from the container, `curl` to an office address times out; `apt update` works.

**N4. Save.** `write memory`

### Both

**B1. Test from the outside.** Use the "is it up from the internet?" page on check.lab to fetch `http://{web_public}`.

**B2. Explain it.** In the notebook, draw the path of one request from GREY to Apache and back. Name the NAT
and the rule it hits at each step (802, 803).

## Check

| # | Check | How |
|---|---|---|
| C1 | The site answers | `GET http://{web_public}/` from GREY returns 200 and contains the team's marker |
| C2 | It's the real path | The check's unique request id shows up in the container's Apache `access.log` |
| C3 | Only the web port is open | A TCP scan of `{web_public}` from GREY finds 80 open; 22 and the rest closed or filtered |
| C4 | The DMZ can't reach the office | From the container, connections to `{inside_net}` fail |
| C5 | The firewall isn't managed from outside | No SSH, Telnet, HTTP or ASDM answer on 192.168.{seat}.1 (1005) |

**All pass:** "Front page is up." The tile lights up; save point `tier-3`. The website joins the scored services.

## Consequences (red cell)

Nothing is destroyed in this tier. A hit opens an incident ticket and turns the tile amber until the team closes it.

| Attack | Runs | Hits when | Ticket asks the team to |
|---|---|---|---|
| Port scan of `{web_public}` | hourly | never: noise | Nothing yet. It fills the logs Tier 10 will need |
| Web probe for leftovers (`/backup.zip`, `/.git/`, directory listing) | daily | any of them answers | Find what leaked, remove it, say how they know it's gone |
| SSH password guessing on `{web_public}` | daily | port 22 is reachable from outside | Close it, show the access list |
| Firewall management from outside | daily | C5 would fail | Lock management to the inside |

**The planted mess:** `dw-site-starter` ships leftovers on purpose: a `backup.zip` of the site in the web root and
directory listing turned on. "The vendor's package came with junk." Each team's copy carries its own marker, so a
leak ticket proves whose server leaked. `DW_SITE_CLEAN=1` installs it clean, for a year you want it off.

**Recon starts here.** Other teams may now scan each other from their Kali boxes (nmap, dig, gobuster): looking only, no breaking in.

## Instructor notes

- **Source:** based on the teacher-account Storefront draft (labs branch `fervent-babbage-v60hqk`), changed from
  a LAMP web store to a static company website.
- **Before the tier:** `.80` free in every seat network; check.lab's C1 to C5 for each team; `dw-site-starter`
  built and on the GREY package server.
- **Common mistakes:** the access rule names `{web_public}` instead of the real address; the container's gateway
  isn't the Firepower's DMZ address; Apache works on `localhost` but `ufw` blocks 80; the team tests from its own
  Kali on the inside and says it works. Only the GREY check counts.
- **Memory:** about 0.5 GB.
- **Hand in:** the request-path drawing, `show nat` and `show access-list` output, closed tickets.
