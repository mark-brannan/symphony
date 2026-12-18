# Host files for a HALOS card

HALOS owns its unit and compose files under `/var/lib/container-apps/` and
overwrites them on `apt upgrade`, so Symphony's changes live in override files
that HALOS never touches.

Who places each file, so no two things own one:

| File | Owner |
|---|---|
| `signalk-healthcheck-override.yml`, `signalk-unit-override.conf`, `traefik-symphony-signalk-host.yml` | `ansible/roles/signalk_container` (overwrites each run; the two overrides restart the unit, the route does not; `host/install.sh` fills the route only when absent) |
| `compose-ntfy.yml` | `scripts/halos_card_prepare.sh` step 6, run from `~/halos-prepare/` |
| `signalk-plugin-pins.txt` | `scripts/halos_card_prepare.sh` step 3, read on the dev box |

`host/install.sh` places the first three files (the two overrides and the
Traefik route) only if absent, restarting the unit for the overrides; it never
touches the last two.

`install.sh` does this only where `signalk-unit.sh` detects the containerised
SignalK; on the OpenPlotter boat card it does nothing for this directory. A
second run changes nothing. To install by hand instead, use the paths below,
then `systemctl daemon-reload` and restart the SignalK unit.

| File | Installs to | Why |
|---|---|---|
| `signalk-healthcheck-override.yml` | `/etc/container-apps/marine-signalk-server-container/symphony.override.yml` | Stock HALOS healthcheck: 60 s start period, then 3 probes 30 s apart (150 s in all). This plugin set cold-starts in 3–4 min on a Pi 4, so autoheal restarted it every ~3 min. 15 min start window, 30 s probe timeout, probe by 127.0.0.1. Also grants the host `i2c` gid 988, without which the containerised SignalK cannot open `/dev/i2c-1` at all. `oom_score_adj: -300` so earlyoom and the kernel pick it last. |
| `signalk-unit-override.conf` | `/etc/systemd/system/marine-signalk-server-container.service.d/symphony.conf` | Adds the override file to HALOS's `docker compose` command line. |
| `compose-ntfy.yml` | run in place from `~/halos-prepare/` by `scripts/halos_card_prepare.sh` (`docker compose -p symphony-ntfy`) | The repo's `compose-ntfy.yml` joins the dev container's vcan namespace, which publishes `:80` and collides with Traefik here. Standalone ntfy on host port 8090, which SignalK (host-network on HALOS) reaches as `localhost:8090`. |
| `traefik-symphony-signalk-host.yml` | `/etc/halos/traefik-dynamic.d/` | Serves SignalK at the root of `signalk.<boat-domain>` instead of Homarr; `/sso` and `/ca` stay with Authelia and the CA download. Traefik reloads it on write. |

Two host settings go with the files. `ansible/roles/can` and
`ansible/roles/base` apply them; by hand they are:

```bash
sudo systemctl disable systemd-networkd-wait-online
sudo apt-get purge marine-influxdb-container
```

Stock HALOS satisfies `network-online.target` through NetworkManager;
networkd manages only `can*`, which never becomes routable, so its
wait-online times out after two minutes on every boot and leaves a failed
unit that the heartbeat reports. `apt-get remove` of the InfluxDB app keeps
its unit file, which still starts at boot and fails; only purge takes it.
## Verifying

Both of the SignalK fixes above fail silently, so check them explicitly after
installing and restarting the unit:

    # i2c reachable from inside the container -- silence is a pass
    sudo docker exec signalk-server python3 -c "open('/dev/i2c-1')"

    # what actually took effect
    sudo docker inspect signalk-server --format '{{json .HostConfig.GroupAdd}}'   # expect ["960","4","988"]
    sudo docker inspect signalk-server --format '{{json .Config.Healthcheck}}'

`pi` is not in the `docker` group on HALOS, so every `docker` command needs
`sudo`. `scripts/halos_preflight.sh` checks the gid without it, from
`/proc/<pid>/status` of the container's `node` process.

Without gid 988 the BME680 tree simply stays empty, which is indistinguishable
from the normal ~10 minute post-restart burn-in, and `i2c-reader` logs only
"devices config is missing". Nothing says why the sensor went quiet.
