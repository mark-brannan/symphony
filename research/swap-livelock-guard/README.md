# Swap-livelock guard

Both HALOS cards swap to 1 GB of zram (`ansible/roles/base`). When memory runs out, the kernel can
thrash in zram while PID 1 stays alive. The hardware watchdog (`ansible/roles/watchdog`) is petted
by systemd, so it never fires, and the card stops answering ping and SSH. Seen on the bench only.

Choice: **earlyoom**, role `ansible/roles/earlyoom`. Nothing is applied on a boat card; the role is
checked on a dev box only.

## Reproduced on main

At `8b9455e`, `grep -ri 'earlyoom\|oomd' ansible/ host/ scripts/` finds nothing. No guard exists.

## The two candidates

| | earlyoom | systemd-oomd |
|---|---|---|
| Reads | `/proc/meminfo`: available RAM and free swap | PSI (`/proc/pressure/memory`) per cgroup, plus swap use |
| Needs | Nothing beyond the package | Kernel PSI, cgroup v2 memory controller, units that opt in with `ManagedOOM*=` |
| Kills | One process, by badness | A whole cgroup (a unit or a container scope) |
| Spare SignalK | `--avoid` on the process name | `ManagedOOMPreference=avoid` on a cgroup. Docker creates the container scopes, so the setting has nowhere to sit |
| Debian 13 | `earlyoom` package, one file of arguments | `systemd-oomd` package, separate from `systemd` |
| Runs under thrash | `-p` raises its priority and it locks its memory | Its own priority is not raised |
| Verified here | Documented behaviour only | Documented behaviour only |

Nothing in this table was run on a HALOS card. The kernel's PSI and cgroup settings on the boat
image are unchecked.

## Why earlyoom

- The trigger is the plain condition the card is in: RAM nearly gone and swap nearly full. It needs
  no kernel feature to be present.
- SignalK runs in a container. systemd-oomd would kill container scopes it cannot be told to spare.
- The `-m 10` threshold is about 400 MB on the 4 GB card, the line `CLAUDE.md` already calls real
  memory pressure. On the 2 GB bench card it is about 200 MB.

systemd-oomd stays the answer if a card is ever moved to units that set `ManagedOOM*=` themselves.
Swapping the role for it later is a new role and a deleted one: no data moves.

## What it kills, and the risk

earlyoom picks the process with the largest badness score. `--avoid` subtracts 300 from the score of
`docker` (the client that holds SignalK's unit up), `dockerd`, `containerd`, `systemd`, `sshd` and
its login sessions, `tailscaled` and `chronyd`, so they are less likely to be picked, never exempt.
The hardware watchdog is systemd's own, so it is covered by the `systemd` entry, and earlyoom never
kills PID 1.

SignalK is spared by `oom_score_adj: -300` on its container (`host/halos/signalk-healthcheck-override.yml`),
which earlyoom reads through `/proc/<pid>/oom_score`. Not by the name `node`: npm runs as `node` too,
in a container of its own (`scripts/halos_signalk_npm.sh`), and is the usual cause of the pressure.
A ~1 GB SignalK on the 2 GB card can still outrank a small unprotected process.

`-s 10` counts all swap, zram and disk alike. `ansible/roles/base` sets zram only and leaves any disk
swap the image brings. On a card that also swaps to a file, free swap can stay above 10% while the
card is already unreachable, and earlyoom never fires. Unchecked: `swapon --show` on both cards. If
either has disk swap, `-s` has to be set from that layout, or to 100 so RAM alone triggers.

Risk: medium. An OOM killer can stop SignalK if nothing else is left to kill, and a card that would
have recovered unaided loses a process. The alternative is a card nobody can reach until someone
pulls its power. What brings a killed SignalK back on a card is unchecked. On HALOS it runs under
`marine-signalk-server-container.service`, a foreground `docker compose up` whose ExecStop is
`docker compose down` (`host/halos/signalk-unit-override.conf`). Killing the `docker` client ends the
unit, and `down` removes the container, so no Docker restart policy applies; whether the unit itself
sets `Restart=` lives in HALOS's unit file, not this repo. `compose-signalk.yml` is the dev stack and
says nothing about the card. My guess, unverified: a kill inside the container is restarted by the
HALOS compose file's restart policy; a kill of the client is not.

Undo: revert the PR. Nothing is applied until the playbook is run against a card.

## Checked

- `ansible-playbook site.yml --check` on a dev box, `ansible-lint` on the role.
- Not checked: that earlyoom acts on a real thrash. That needs a card and a memory hog, and no card
  was touched. A RUNBOOK step for it follows in its own PR.
