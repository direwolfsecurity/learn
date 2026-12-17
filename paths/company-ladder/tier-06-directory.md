# Tier 6: Directory

| | |
|---|---|
| **Phase** | Battle buddy (last tier as a pair) |
| **Comes after** | Tier 5 |
| **Unlocks** | Tier 7 |
| **Time** | 2 days of training, 3 days of building |
| **CIP 11.0901** | 409, 410, 1004, 1007, 1103, 1104 |

## The story

> The company has hired. Everyone shares one password, it's on a sticky note, and when a file disappeared
> nobody could say who deleted it. Give every person their own login, and one place to manage them all.

## What the team can show at the end

- A domain controller runs the company's office: users, groups, password policy.
- Office PCs and the mail server use domain logins.
- The office finds names through the domain controller.
- The domain controller can't be reached from the DMZ or the internet.

## Learn first

| Pack | Type | Status |
|---|---|---|
| `windows-command-line` Windows command line basics | Cards | exists |
| **Directories: domains, users, groups, Kerberos, LDAP** | Cards | **new** (1004) |
| **Passwords and policy: length, lockout, MFA, spraying** | Cards | **new** (1007, 1103) |

## Try it (optional)

| Lab | Status | What |
|---|---|---|
| **Stand up a domain** | **new** | Throwaway Samba AD: make a domain, add users, join a client, break a password policy on purpose |

## Build

| Placeholder | Value |
|---|---|
| `{dc_ip}` | 10.10.10.10 |
| `{realm}` | `CORP.{DOMAIN}` (upper case) |
| `{netbios}` | a short company name, such as `ACME` |

### Server owner

**S1. Make the domain controller.**

**Goal:** an Ubuntu VM (not a container) on the inside network, to run the domain.

**Do:** in [your team's Proxmox]({proxmox_url}) (`https://<your Proxmox>:8006`), **Create VM**:
- **Name** `dc`, **ISO** Ubuntu 24.04 Server, **type** Linux.
- **CPU** 2 cores, **memory** 2 GB, **disk** 20 GB.
- **Bridge** `vmbr1`, **VLAN tag** `10` (the inside network).

During the Ubuntu install, set a static address `{dc_ip}/24`, gateway `10.10.10.254`, and (for now) DNS
`172.16.11.10`; set the login password to `chiapet`. S2 turns this box into the office's own DNS server.

**Hint:** A domain controller is the most trusted machine in the company. It lives on inside, never in the DMZ. It is
a VM, not a container, because Samba's directory needs its own kernel.

**S2. Make the domain.**

**Do:**
```
apt install samba krb5-user winbind smbclient
samba-tool domain provision --use-rfc2307 --realm={realm} --domain={netbios} --server-role=dc --dns-backend=SAMBA_INTERNAL
```
When it asks, set the DNS forwarder to `172.16.11.10`.

**Expect:** `samba-tool domain level show` works; `host -t SRV _ldap._tcp.{realm}` answers.

**S3. People and groups.**

**Goal:** one account per staff member on the website, in groups by job.

**Do:** use these commands, then make the groups `Staff`, `IT` and `Management`:
```
samba-tool user create
samba-tool group add
samba-tool group addmembers
```

**Expect:** `samba-tool user list` matches the staff page.

**S4. The password policy.**

**Goal:** a policy the team can defend in writing.

**Do:** `samba-tool domain passwordsettings set` with a minimum length of 12, history, and a lockout after failed tries.

**Expect:** a short password is refused when you set it.

**S5. Join the office.**

**Do:** on the Kali office PC, `realm join {realm}`. On the mail server, point Dovecot's logins at the directory (LDAP).

**Expect:** a domain user logs in on the office PC and reads mail with the same password.

### Network owner

**N1. Office DNS through the DC.**

**Do:** change the DHCP option: `dhcpd dns 10.10.10.10 interface inside`.

**Expect:** a fresh lease on the office PC shows .10 as its DNS server; outside names still resolve (through the forwarder).

**N2. Keep the DC private.**

**Goal:** nothing outside the office can reach the DC.

**Expect:** the DMZ access list from Tier 2 already blocks it. Prove it from the DMZ boxes, except LDAP from the mail server.

**Do:** allow exactly one hole: TCP 636 (LDAPS) from 10.9.9.25 to 10.10.10.10, placed above the DMZ deny.

**Hint:** Every hole from the DMZ into the office is a path an attacker will try. Keep it to one host and one port, and write down why.

**N3. Save.** `write memory`

### Both

**B1. The account policy.** One page: who gets an account, who removes it when they leave, the password rules and why (1103, 1104).

## Check

| # | Check | How |
|---|---|---|
| C1 | The domain works | From the team's Proxmox: `kinit checkuser@{realm}` on the DC succeeds |
| C2 | The office uses it | The office PC's lease has DNS .10; `id checkuser@{realm}` resolves on the office PC |
| C3 | The policy holds | Setting an 8-character password on the check account is refused |
| C4 | The DC is private | No port on 10.10.10.10 answers from GREY; from the DMZ only 636 answers, and only from .25 |
| C5 | Mail uses the directory | check.lab logs in to IMAPS with the check account's domain password |

**All pass:** "Everyone has their own login." Save point `tier-6`. The directory joins the scored services.

## Consequences (red cell)

| Attack | Runs | Hits when | Ticket |
|---|---|---|---|
| Password spraying on IMAPS, using names from the staff page | weekly | an account logs in | Reset it, explain lockout, decide what the staff page should show |
| Try last year's leaked password list | weekly | a reused password works | Find who reused it; add a banned-password list |
| Look for LDAP from the DMZ | daily | the DC answers on anything but 636 from .25 | Close it, show the access list |

## Instructor notes

- **Before the tier:** a check account per team (`checkuser`), created by the team in S3 with a password from the teacher.
- **Common mistakes:** provisioning on a machine whose hostname resolves to 127.0.1.1; systemd-resolved holding
  port 53 so Samba's DNS won't start; the realm in lower case; the office still getting the old DNS server until its lease renews.
- **Memory:** about 2 GB.
- **Hand in:** the account policy.
