# Tier 0: Reset

The starting point every seat goes back to at the end of a year (or when the teacher resets a seat).
Ansible pushes it to every Firepower. Everything else is the students' job.

## Kept (the teacher's, not the students')

- Hostname, domain name, users and AAA.
- The switch ports, VLANs, `nameif`, security levels and interface addresses.
- The management interface, its routes, and SSH/ASDM from the management side only.
- `logging host outside {range_syslog}`: the teacher's view of every team, all year.
- **An open firewall, on purpose:** `access-list OUTSIDE_IN extended permit ip any any`, applied to outside.
  The class starts open and locks it down tier by tier (see the lockdown plan below).
- **Ping everywhere from day one:** `icmp permit any` on inside, DMZ and outside, and `inspect icmp` in
  `global_policy`. Ping is the class's main test tool; it is turned off later, on purpose.

## Removed (students build these)

- The default route.
- DNS lookup.
- All NAT.
- The DHCP server on inside.
- SSH and ASDM from inside.

## The lockdown plan

The firewall starts wide open and gets tighter as the company grows. Each step is a tier's job.

| When | What closes or opens | Why then |
|---|---|---|
| Tier 0 Reset | Nothing closed. `permit ip any any`, ping everywhere | Day one has to just work |
| Tier 2 Front door | `permit ip any any` is replaced by `permit icmp any any`: everything closed except ping | Close the doors before anything public goes up; keep the test tool |
| Tier 3 Front page | Opens web to .80 | The first public server |
| Tier 4 On the map | Opens DNS to .53 | The company's name |
| Tier 5 Mail and locks | Opens mail to .25 and HTTPS to .80 | Mail, and encryption |
| Tier 7 Open for business | Opens only what the specialty needs to .50 | The business |
| Tier 9 NOC | Ping from the internet closes; the VPN opens to .194 | Monitoring now does ping's job |
| Tier 10 SOC | The decoy opens to .23 | Anyone who touches it is an alert |

## The Basics (individual phase, before Tier 1)

Each student, on their own Firepower, before Tier 1:

**SSH to the firewall.** The Firepower only offers older SSH crypto, and a modern SSH client (Kali, Windows,
macOS) refuses it with an error like `no matching key exchange method`, `no matching host key type` or
`no matching cipher`. Turn the old crypto back on for the firewall only:

```
ssh -o KexAlgorithms=+diffie-hellman-group14-sha1,diffie-hellman-group1-sha1 \
    -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa \
    -o Ciphers=+aes128-cbc,aes256-cbc <your login>@<firewall address>
```

To type it once instead of every time, put this in `~/.ssh/config` on your Kali box (change `Host` to your
firewall's address), then `ssh <your login>@<firewall address>` just works:

```
Host 10.10.10.254
    KexAlgorithms +diffie-hellman-group14-sha1,diffie-hellman-group1-sha1
    HostKeyAlgorithms +ssh-rsa
    PubkeyAcceptedAlgorithms +ssh-rsa
    Ciphers +aes128-cbc,aes256-cbc
```

The `+` adds the old choices to the list without removing the modern ones. Use these settings for the
range's Cisco gear only, never for an ordinary server.

- Log in over SSH from the management side; reach `enable` and `configure terminal`.
- Open ASDM and find the same settings there.
- Read the config: `show running-config`, `show nameif`, `show interface ip brief`, `show switch vlan`.
- Save and compare: `write memory`, then `show startup-config`.

## Instructor notes

- The reset playbook and the per-seat config template live in the range repo.
- Reset takes the `tier-0` save point for every seat right after it runs.
- Learn first for the Basics: `osi-and-tcp-ip`, `ip-addressing`, `netmap-team-network`.
