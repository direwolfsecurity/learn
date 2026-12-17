# Tier 8: Producing

| | |
|---|---|
| **Phase** | Team |
| **Comes after** | Tier 7 |
| **Unlocks** | Tier 9 |
| **Time** | 1 day of training, 2 days of building |
| **CIP 11.0901** | 804, 1002, 1006, 1102 |

## The story

> The city is paying for what you make. Every minute your service runs, you produce. Every minute it's down,
> you make nothing, and the city notices. Hook the business up to the city's ledger.

## What the team can show at the end

- The specialty server is a mining rig on the team's resource server (Electricity, Water, Patients, Diplomas...).
- Every team member's flag is on the rig, and every member has collected into their own wallet.
- The DMZ talks to the outside world only on the ports the company needs.

## How production works

- Each resource has its own ClassCoin server, with its own skin. A student's key and address work on every one of
  them, with a separate balance on each.
- The specialty server runs the ClassCoin miner as a rig. Each block it finds is split among the flag holders on
  that rig, and lands in their collectors. Players collect into their own wallets.
- **Production is gated by health.** The service checker pauses the rig whenever the specialty's checks fail and
  resumes it when they pass. A pause is a ClassCoin server setting, not a chain rule.
- **Anyone who gets onto the server can plant a flag** and take a share. That is ClassCoin's flag game: shields and
  the raid cap limit the damage, but the defense is keeping intruders out (and noticing them).
- Resources are not grades. Teams trade with each other by transfer and through Rosenbank.

## Learn first

| Pack | Type | Status |
|---|---|---|
| **The ClassCoin game: rigs, flags, collectors, vaults** | Cards | **new** |
| **Egress filtering: why outbound rules matter** | Cards | **new** (1002) |
| **Read a capture: stratum mining traffic** | PCAP | **new** (plain-text on purpose) |

## Build

`{resource_server}` is the team's resource server; the teacher gives its name, the rig id and the rig key.

### Specialty owner

**P1. Install the miner.**

**Do:** on the specialty server (`curl` is not in a stock Ubuntu box, so install it first):
```
apt install curl
curl -O http://{resource_server}:8080/install.sh
less install.sh
```
Read the script, then run it with the rig id and key from the teacher. Rig class: `dedicated`.

**Expect:** `systemctl status classcoin-miner` is running; the status line shows shares accepted.

**Hint:** Read a script before you run it as root. Every time.

**P2. Make sure the business comes first.**

**Expect:** the miner runs at the lowest priority (`Nice=19`, idle scheduling). The specialty's health check stays fast while mining.

### Everyone

**E1. Your player page.** Log in to the resource server's player page, link your wallet, and copy your flag token.

**E2. Plant your flag.** Put a file named after your alias, holding your token, in `/opt/classcoin/flags/` on the rig.

**Expect:** within a minute, the rig's page lists you as a flag holder.

**E3. Collect.** After a few blocks, collect into your own wallet.

### Network owner

**N1. Narrow the DMZ's way out (egress filtering).**

**Goal:** replace the Tier 2 `permit ip DMZ-NET any` with only what the company needs.

**Do:** permit, from the right servers only: web and updates to `mirror.lab`, DNS to `172.16.11.10`, mail out from .25,
the miner (TCP 3333) from .50 to `{resource_server}`, LDAPS to the DC. Then remove the broad permit.

**Expect:** every service check still passes; `apt update` still works; a random outbound connection from the DMZ fails.

**Hint:** Add the narrow rules first, test, then remove the broad one, the same way you closed the front door in Tier 2.

**N2. Save.** `write memory`

### Security lead

**L1. Protect the flag folder.** Decide who may write to `/opt/classcoin/flags/` and set the permissions. Write down how you would notice a flag that isn't yours.

## Check

| # | Check | How |
|---|---|---|
| C1 | The rig is mining | The resource server shows the rig with a share in the last 5 minutes |
| C2 | The team holds the flags | Every team member's alias is a counted flag on the rig |
| C3 | Everyone has collected | Each member's wallet has at least one collect on the chain |
| C4 | The gate works | The teacher stops the specialty service; within one round the rig is paused; it resumes after the service returns |
| C5 | The DMZ is filtered | From each DMZ server, a connection to a port the company doesn't use fails |

**All pass:** "Producing." The tile flashes each time the rig finds a block; save point `tier-8`.

## Consequences (red cell)

| Attack | Runs | Hits when | Ticket |
|---|---|---|---|
| Plant a red flag on the rig | after any foothold | the flag is counted | Remove it, find how red got in, close it |
| Outbound callback from a DMZ server | daily | red's test connection gets out | Tighten egress; show the rule |
| Sniff the stratum traffic | weekly | (always: stratum is plain text) | Explain what the capture shows and what an attacker could do with the rig key |

From this tier on, other teams in Compete may also try to plant flags on each other's rigs, under the rules of engagement.

## Instructor notes

- **Before the tier:** one ClassCoin server per resource in use, with its skin; each team's rig registered; the
  checker allowed to pause and resume rigs on each server.
- **Fairness:** every specialty server gets the same number of miner workers (`rig.config`), so a bigger VM doesn't win.
- **Memory:** a little CPU, no new machines.
- **Hand in:** the egress rule sheet and the flag-folder plan.
