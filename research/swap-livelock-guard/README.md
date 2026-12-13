# Swap-livelock guard

Both HALOS cards swap to 1 GB of zram (`ansible/roles/base`). When memory runs out, the kernel can
thrash in zram while PID 1 stays alive. The hardware watchdog (`ansible/roles/watchdog`) is petted
by systemd, so it never fires, and the card stops answering ping and SSH. Source:
`intermediate_files/claude_slop/halos-swap-review-2026-09-03.md`, item 1. Seen on the bench only.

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

earlyoom picks the process with the largest badness score. `--avoid` lowers the score for `node`
(SignalK), `dockerd`, `containerd`, `systemd`, `sshd`, `tailscaled` and `chronyd`, so they go last,
not never. The hardware watchdog is systemd's own, so it is covered by the `systemd` entry, and
earlyoom never kills PID 1.

Risk: medium. An OOM killer can stop SignalK if nothing else is left to kill, and a card that would
have recovered unaided loses a process. The alternative is a card nobody can reach until someone
pulls its power. SignalK's compose service sets `restart: unless-stopped` (`compose-signalk.yml`), so Docker brings a killed container back.

Undo: revert the PR. Nothing is applied until the playbook is run against a card.

## Checked

- `ansible-playbook site.yml --check` on a dev box, `ansible-lint` on the role.
- Not checked: that earlyoom acts on a real thrash. That needs a card and a memory hog, and no card
  was touched. A RUNBOOK step for it follows in its own PR.
