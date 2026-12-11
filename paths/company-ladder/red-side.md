# The red side

**Draft.**

Red starts as an automated red cell. The students take it over once the class learns pen testing at the end
of the year. Until then, the house red team keeps every company honest and gives the defense tiers something real to find.

## The automated red cell

- **Plays, not people.** Ansible plays run from REDCELL on a schedule. Each play starts when a team passes the tier
  that makes it relevant, and it is the same for every team.
- **Each play is a technique with an ATT&CK id.** The same technique is also a Practice lab, so students later run
  by hand what was done to them.
- **Nothing is destroyed** until the final weeks. A hit opens an incident ticket and turns the team's tile amber.
  On a specialty server, a hit can also plant a red flag on the ClassCoin rig, which costs the team production.
- **The red ledger.** Every action is logged with time, team, target and technique. The teacher can audit what
  happened, and in Tier 10 a team's incident report is graded against the ledger.
- **Old assets are red's hideout.** After the regroup, the companies a team didn't choose stay on the game
  network. Red can land there and hop toward the final build.

| Play | Starts at tier | Runs | Hits when | ATT&CK |
|---|---|---|---|---|
| Scan the outside address | 1 | Hourly | Never: background noise for the logs | T1046 |
| Log in to firewall management from outside | 2 | Daily | SSH, Telnet or ASDM answers | T1110, T1078 |
| Probe the website for leftovers | 3 | Daily | A backup file, `.git` or directory listing answers | T1595.003, T1213 |
| Guess SSH passwords on public servers | 3 | Daily | Port 22 is open to the outside | T1110.001 |
| Zone transfer and open-resolver tests | 4 | Daily | DNS gives its zone away or answers for others | T1590.002 |
| Spoofed mail from the boss | 5 | Weekly | It lands in a staff inbox | T1566 |
| Password spraying with names from the website | 6 | Weekly | A domain account logs in | T1110.003 |
| Default passwords and known CVEs on the specialty app | 7 | Daily | The app lets red in | T1190, T1078.001 |
| Plant a red flag on the ClassCoin rig | 8 | After any foothold | The flag is counted | T1565.001 |
| Take the specialty service down once | 9 | Once | The team finds out from a customer, not its monitor | T1489 |
| Staged intrusion with persistence | 10 | Once per team | Always: it is the exercise | T1053, T1136 |

## Handing red to the students

1. **Recon from Tier 3 on.** nmap, dig and gobuster against other teams as soon as there is something to scan:
   looking only, no breaking in.
2. **Run the plays by hand.** Each automated play becomes a Practice lab. Students run the same technique against a
   throwaway target, then read its line in the red ledger.
3. **Students as red cell.** Students take over plays against other teams in Compete (flags on rigs from Tier 8),
   under the rules of engagement, with every action logged to the ledger like the automated ones.
4. **Final Red v Blue,** last week of April, with the automated plays still running as background noise.
