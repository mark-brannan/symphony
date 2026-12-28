#!/usr/bin/env bash
# Before the HALOS card leaves home: check the build against the boat card.
#
#   scripts/halos_preflight.sh [host]      default host: symphony-halos
#
# One `ok`/`FAIL` line per item, non-zero exit if any failed. Run from a
# tailnet machine with sops access; needs ssh to the host and to symphony-pi.
# Nothing can be fetched at the boat, so every line must be ok.
# shellcheck disable=SC2015,SC2016
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

HOST="${1:-symphony-halos}"
BOAT=symphony-pi
NAME="${CARD_NAME:-$HOST}"   # tailnet name, when HOST is an address (the HALPI2 from the WSL box)
D=/var/lib/container-apps/marine-signalk-server-container/data/data
DOMAIN=$(sops --decrypt --extract '["boat_domain"]' secrets/symphony.sops.yaml)
rc=0
say() { printf '%-5s %-10s %s\n' "$1" "$2" "$3"; [ "$1" = ok ] || rc=1; }
r() { ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 "pi@$1" "$2" 2>/dev/null; }

# `id enabled version` per plugin from the running server, not from files: a
# config file that exists but never loaded is exactly the failure to catch.
# /skServer/plugins needs an admin login; the captain password goes over stdin.
plugins() {
  printf '{"username":"captain","password":"%s"}' "$(sops --decrypt --extract '["signalk_captain_password"]' secrets/symphony.sops.yaml)" \
    | ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 "pi@$1" 'T=$(curl -s -m 20 -H "Content-Type: application/json" -X POST 127.0.0.1:3000/signalk/v1/auth/login --data-binary @- | python3 -c "import json,sys; print(json.load(sys.stdin).get(\"token\",\"\"))"); curl -s -m 30 -H "Authorization: Bearer $T" 127.0.0.1:3000/skServer/plugins' 2>/dev/null \
    | python3 -c 'import json,sys
for p in json.load(sys.stdin): print(p["id"], "on" if p.get("data",{}).get("enabled") else "off", p.get("version",""))' 2>/dev/null | sort
}
# EXPECT / CONFIG_EXPECT: shared with halos_config_sync.sh so the two can't
# disagree about which files are the card's own settings. Excluded by name in
# the sync: without this the state line below FAILs on every card forever,
# which teaches the operator to skip reading it.
. scripts/halos_disabled_plugins.sh
# Present on one card only, by the images rather than the build: app-dock is bundled
# by the boat's npm server but not the HALOS image; polar-performance the reverse;
# instrument-light is off on the boat and never loads on HALOS (serialport bindings).
IMAGE_ONLY="signalk-app-dock signalk-polar-performance-plugin signalk-instrument-light-plugin"

out=$(r "$HOST" 'echo $(hostname) $(hostname -d) $(cut -d= -f2 /run/halos/domain.env) $(tailscale status --self --peers=false | awk "{print \$2}")')
[ "$out" = "signalk $DOMAIN signalk.$DOMAIN $NAME" ] && say ok host "$out" || say FAIL host "${out:-no answer} (want: signalk $DOMAIN signalk.$DOMAIN $NAME)"

# The HALPI2 (CM5) carries its own CAN (mcp251xfd) and UART (ttyAMA4); the Pi 4
# card gets the PiCAN-M lines and /dev/serial0 (ansible/host_vars/symphony-halpi2.yml).
missing=$(r "$HOST" 'if grep -q "Compute Module 5" /proc/device-tree/model; then LINES="dtparam=i2c_arm=on dtoverlay=mcp251xfd dtoverlay=uart4-pi5"; DEVS="/dev/ttyAMA4 /dev/i2c-1"
else LINES="dtparam=i2c_arm=on dtparam=spi=on enable_uart=1 dtoverlay=mcp2515-can0"; DEVS="/dev/serial0 /dev/i2c-1"; fi
for l in $LINES; do grep -q "^$l" /boot/firmware/config.txt || echo "config.txt:$l"; done
grep -q cgroup_enable=memory /boot/firmware/cmdline.txt || echo cmdline:cgroup_enable=memory
grep -q regdom=US /boot/firmware/cmdline.txt || echo cmdline:regdom=US
grep -qw memory /sys/fs/cgroup/cgroup.controllers || echo cgroup:memory
grep -qs "^i2c-dev" /etc/modules-load.d/*.conf || echo modules-load:i2c-dev
for d in $DEVS; do [ -e $d ] || echo "missing:$d"; done' | tr '\n' ' ')
[ -z "$missing" ] && say ok boot "overlays cgroup regdom i2c-dev, devices present: $(r "$HOST" 'if grep -q "Compute Module 5" /proc/device-tree/model; then echo /dev/ttyAMA4 /dev/i2c-1; else echo /dev/serial0 /dev/i2c-1; fi')" || say FAIL boot "$missing"

out=$(r "$HOST" 'echo $(nmcli -g 802-11-wireless.ssid con show Symphony 2>/dev/null) $(nmcli -g 802-11-wireless.ssid con show Halos-AP 2>/dev/null)')
[ "$out" = "Symphony SignalK" ] && say ok wifi "profile Symphony; hotspot Halos-AP ssid SignalK" || say FAIL wifi "got '${out}' (want: Symphony SignalK)"

# Both cards run the hotspot on a virtual AP interface next to the WiFi client
# (boat: wlan9; HALOS: wlan0ap), so the AP must be up on wlan0ap regardless of
# which client network is present.
out=$(r "$HOST" 'echo $(nmcli -t -f NAME,DEVICE con show --active | grep "^Halos-AP:" ) $(nmcli -g connection.autoconnect con show Halos-AP) $(ip -br link show wlan0ap 2>/dev/null | awk "{print \$2}")')
[ "$out" = "Halos-AP:wlan0ap yes UP" ] && say ok hotspot "Halos-AP active on wlan0ap, autoconnect, link UP" || say FAIL hotspot "got '$out' (want: Halos-AP:wlan0ap yes UP)"

# can0 is only ever seen at the boat, so check every piece it needs at home.
out=$(r "$HOST" 'M=mcp251x; grep -q "Compute Module 5" /proc/device-tree/model && M=mcp251xfd
echo $(/usr/sbin/modinfo -n $M >/dev/null 2>&1 && echo mcp251x) $(/usr/sbin/modinfo -n can_raw >/dev/null 2>&1 && echo can_raw) $(systemctl is-enabled systemd-networkd 2>/dev/null) $(grep -qs "BitRate=250000" /etc/systemd/network/80-can.network && echo 250k) $(systemctl is-enabled systemd-networkd-wait-online 2>/dev/null)')
[ "$out" = "mcp251x can_raw enabled 250k disabled" ] && say ok can "modules present, networkd enabled, 80-can.network 250 kbit, wait-online disabled" || say FAIL can "got '$out' (want: mcp251x can_raw enabled 250k disabled)"

# A hang at the boat is only diagnosable if the journal survives the reboot
# and the hardware watchdog actually resets a wedged box (bench hung 3 h on 2026-09-03).
# Two boots on disk is the only proof persistence survives a reboot, so that is
# what this asserts. A card configured correctly but not yet rebooted reads
# 'staged' -- still a FAIL (it is unproven), but a different fix from a card
# whose Storage= is wrong, and the two were indistinguishable before.
out=$(r "$HOST" 'boots=$(journalctl --list-boots -q 2>/dev/null | wc -l)
if [ -d /var/log/journal ] && [ "$boots" -gt 1 ]; then echo -n persistent
elif [ -d /var/log/journal ]; then echo -n "staged(1 boot on disk; reboot to prove it)"
else echo -n volatile; fi
echo " $(systemctl show -p RuntimeWatchdogUSec --value) $([ -c /dev/watchdog ] && echo dev)"')
[ "$out" = "persistent 30s dev" ] && say ok journal "journal persistent across boots; watchdog 30 s on /dev/watchdog" || say FAIL journal "got '$out' (want: persistent 30s dev)"

# The files the `state` line excludes (CONFIG_EXPECT) are asserted here instead.
# Ignoring a by-design difference and asserting one look identical while
# everything is fine, and opposite the moment something eats it: the RUNBOOK's
# own boat rsync overwrote all of them on 2026-09-04 and no check failed. This
# check guards the card's Venus MQTT host and the EXPECT plugin disables; the
# plugin names arrive as arguments, so the list lives only in
# halos_disabled_plugins.sh.
OVERRIDE_CHECK='import json, sys
bad = []
for n in sys.argv[1:]:
    if json.load(open(n + ".json")).get("enabled") is not False:
        bad.append(n + "=enabled")
h = json.load(open("venus.json")).get("configuration", {}).get("MQTT", {}).get("host")
if h != "192.168.8.107":
    bad.append("venus.MQTT.host=" + str(h))
print(" ".join(bad) if bad else "ok")'
out=$(r "$HOST" "cd $D/plugin-config-data 2>/dev/null && python3 - $EXPECT <<'PYEOF'
$OVERRIDE_CHECK
PYEOF
")
[ "$out" = ok ] && say ok overrides "$(echo "$EXPECT" | wc -w) plugins disabled, venus MQTT.host 192.168.8.107" \
  || say FAIL overrides "${out:-could not read plugin-config-data} -- the boat rsync reverts these; see runbooks/halos_swap.md 'Sync the SignalK config'"

# The SignalK state was copied from the boat on 2026-09-02 and the boat keeps
# changing it. Config files (not runtime data) and the *installed* plugin
# versions must match on swap day, or the new card boots with stale settings
# or older plugins. The two forks and the expected-off plugins differ by
# decision and are skipped, as is the superseded duplicate the card drops.
inventory() { # inventory <host> <state dir>
  r "$1" "cd $2 && for f in settings.json security.json baseDeltas.json red/flows.json plugin-config-data/*.json; do [ -f \"\$f\" ] && printf '%s %s\n' \"\$(sha256sum < \"\$f\" | cut -c1-16)\" \"\$f\"; done
for d in \$(python3 -c 'import json; print(\" \".join(sorted(json.load(open(\"package.json\"))[\"dependencies\"])))'); do printf '%s@%s\n' \"\$d\" \"\$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))[\"version\"])' node_modules/\$d/package.json 2>/dev/null || echo NOTINSTALLED)\"; done" | sort
}
theirs=$(inventory "$BOAT" .signalk); mine=$(inventory "$HOST" "$D")
if [ -z "$theirs" ] || [ -z "$mine" ]; then
  say FAIL state "could not inventory .signalk (boat $(echo "$theirs" | grep -c .) lines, $HOST $(echo "$mine" | grep -c .) lines)"
else
  raw=$(diff <(echo "$theirs") <(echo "$mine") | grep '^[<>]' | sed 's/^\([<>]\) [0-9a-f]\{16\} /\1 /' | grep -vE "^[<>] (bt-sensors-plugin-sk|signalk-plugin-watchdog|${SUPERSEDED}|${EXPECT// /|})@" | grep -vE "^[<>] plugin-config-data/(${CONFIG_EXPECT})$")
  # A plugin installed on both sides at different versions is not a gate (the
  # boat updates plugins; the card runs what it was built with). A missing
  # plugin, or any config file, still FAILs.
  drift=$(echo "$raw" | awk '/@NOTINSTALLED$/ {next} /^[<>] [^ ]+@[^ ]+$/ {n=$2; sub(/@[^@]*$/,"",n); side[n] = side[n] substr($1,1,1)} END {for (n in side) if (side[n] ~ /</ && side[n] ~ />/) print n}' | sort)
  out=$(echo "$raw" | grep -vE "^[<>] ($(echo "$drift" | paste -sd'|' | sed 's/^$/^$/'))@" | tr '\n' ' ')
  note=""; [ -n "$drift" ] && note="; plugin version drift only (not a gate): ${drift//$'\n'/ }"
  [ -z "$out" ] && say ok state "config files match the boat, every boat plugin installed (forks, expected-off and venus skipped)$note" || say FAIL state "differs from the boat (< boat, > halos): $out-- see runbooks/halos_swap.md 'Sync the SignalK config'"
fi

boatp=$(plugins "$BOAT"); hostp=$(plugins "$HOST")
if [ -z "$boatp" ] || [ -z "$hostp" ]; then
  say FAIL plugins "could not list plugins (boat: $(echo "$boatp" | grep -c .), $HOST: $(echo "$hostp" | grep -c .)) — login or server down"
else
  # id+enabled must match except EXPECT (boat on, halos off); versions differ only for the two forks.
  unexpected=$(diff <(echo "$boatp" | awk '{print $1, $2}') <(echo "$hostp" | awk '{print $1, $2}') | grep '^[<>]' | grep -vE "^[<>] (${EXPECT// /|}|${IMAGE_ONLY// /|}) " | tr '\n' ';')
  absent=; for p in $EXPECT; do echo "$hostp" | grep -q "^$p off" || absent="$absent $p"; done
  pins=$(r "$HOST" "python3 -c 'import json; d=json.load(open(\"$D/package.json\"))[\"dependencies\"]; print(d.get(\"bt-sensors-plugin-sk\",\"MISSING\"), d.get(\"signalk-plugin-watchdog\",\"MISSING\"))'")
  fix=$(r "$HOST" "grep -c getBluetoothSession $D/local-plugins/bt-sensors-plugin-sk/index.js")
  if [ -z "$unexpected" ] && [ -z "$absent" ] && [ "$pins" = "file:local-plugins/bt-sensors-plugin-sk file:local-plugins/signalk-plugin-watchdog" ] && [ "${fix:-0}" -gt 0 ]; then
    say ok plugins "$(echo "$hostp" | grep -c .) loaded, $(echo "$hostp" | grep -c ' on ') on; same set and states as the boat except the $(echo "$EXPECT" | wc -w) expected-off and $(echo "$IMAGE_ONLY" | wc -w) image-only; forks pinned, D-Bus fix present"
  else
    say FAIL plugins "unexpected diffs (< boat, > $HOST): ${unexpected:-none}; expected-but-not-off:${absent:- none}; pins: $pins; fix grep: ${fix:-0}"
  fi
fi

# Both npm names register the one plugin id, so neither `state` nor `plugins`
# sees the duplicate; read the card's own package.json.
dup=$(r "$HOST" "python3 -c 'import json; d=json.load(open(\"$D/package.json\"))[\"dependencies\"]; print(\"both\" if \"$SUPERSEDED\" in d and \"$SUPERSEDED_BY\" in d else \"ok\")'")
[ "$dup" = ok ] && say ok superseded "$SUPERSEDED absent beside $SUPERSEDED_BY" || say FAIL superseded "card package.json lists $SUPERSEDED beside $SUPERSEDED_BY: delete the first, then run scripts/halos_signalk_npm.sh on the card"

# The override's two effects fail silently (host/halos/README.md); the gid is read
# from the container's node process because `pi` cannot run docker on HALOS.
out=$(r "$HOST" 'echo $(systemctl is-active marine-signalk-server-container) $(curl -s -m 10 127.0.0.1:3000/signalk | python3 -c "import json,sys; print(json.load(sys.stdin)[\"server\"][\"version\"])" 2>/dev/null) $([ -f /etc/container-apps/marine-signalk-server-container/symphony.override.yml ] && [ -f /etc/systemd/system/marine-signalk-server-container.service.d/symphony.conf ] && echo override) $(grep -q "^Groups:.* 988 " /proc/$(pgrep -f "^node /home/node/signalk" | head -1)/status 2>/dev/null && echo gid988)')
[[ "$out" == "active 2."*" override gid988" ]] && say ok signalk "$out (healthcheck override installed, i2c gid in the SignalK process)" || say FAIL signalk "got '$out' (want: active <version> override gid988)"

# A card under 3 GB cannot run the databases next to SignalK (measured: the
# 2 GB bench swaps SignalK to death); there they only have to start at boot.
small=$(r "$HOST" 'free -m | awk "/Mem:/{print (\$2 < 3000)}"')
if [ "$small" = 1 ]; then
  out=$(r "$HOST" 'systemctl is-active telegraf chrony boat-heartbeat.timer signalk-ble-check.timer marine-signalk-server-container halos-core-containers; systemctl is-enabled marine-questdb-container marine-grafana-container' | paste -sd" ")
  [ "$out" = "active active active active active active enabled enabled" ] && say ok services "6 active; questdb grafana enabled at boot (not run on a <3 GB card)" || say FAIL services "telegraf chrony heartbeat.timer ble-check.timer signalk core questdb grafana: $out"
else
  out=$(r "$HOST" 'systemctl is-active telegraf chrony boat-heartbeat.timer signalk-ble-check.timer marine-signalk-server-container marine-questdb-container marine-grafana-container halos-core-containers | paste -sd" "')
  [ "$out" = "active active active active active active active active" ] && say ok services "8 active" || say FAIL services "telegraf chrony heartbeat.timer ble-check.timer signalk questdb grafana core: $out"
fi

# is-active above proves these are up right now, not that they come back
# after a power cycle -- that gap is exactly what left the bench card
# unreachable on 2026-09-04 (tailscaled was up, but not enabled at boot).
out=$(r "$HOST" 'systemctl is-enabled tailscaled docker ssh chrony telegraf | paste -sd" "')
[ "$out" = "enabled enabled enabled enabled enabled" ] && say ok autostart "tailscaled docker ssh chrony telegraf all enabled at boot" || say FAIL autostart "tailscaled docker ssh chrony telegraf: $out (want: all enabled)"

out=$(r "$HOST" 'echo $(systemctl is-enabled marine-avnav-container marine-opencpn-container 2>&1 | paste -sd,) $(systemctl is-active marine-avnav-container marine-opencpn-container | paste -sd,) influxdb:$(dpkg-query -W -f="${db:Status-Status}" marine-influxdb-container 2>/dev/null || echo absent)')
# A fresh Marine image never had AvNav or OpenCPN; not-found is as good as disabled.
[[ "$out" =~ ^(disabled|not-found),(disabled|not-found)\ inactive,inactive\ influxdb:absent$ ]] && say ok staydown "avnav opencpn absent or disabled, inactive; influxdb app absent" || say FAIL staydown "$out"

out=$(r "$HOST" 'journalctl -t boat-heartbeat -n 1 --no-pager -o cat')
case "$out" in *"ping ok"*) say ok heartbeat "$out" ;; *) say FAIL heartbeat "${out:-no heartbeat log yet}" ;; esac

# A container with no (healthy)/(unhealthy) word never gets watched by
# autoheal at all — that gap is the whole reason this line exists.
out=$(r "$HOST" 'docker ps --format "{{.Names}} {{.Status}}"' | grep -v '(healthy)' | tr '\n' ';')
[ -z "$out" ] && say ok containers "all report (healthy)" || say FAIL containers "no/bad health: ${out%;}"

out=$(r "$HOST" 'curl -s -m 10 "127.0.0.1:9000/exec?query=select%20count()%20from%20cpu" | python3 -c "import json,sys; print(json.load(sys.stdin)[\"dataset\"][0][0])" 2>/dev/null; curl -s -m 10 "127.0.0.1:9000/exec?query=select%20max(ts)%20from%20signalk" | python3 -c "
import json,sys,datetime; t=json.load(sys.stdin)[\"dataset\"][0][0]
print(int((datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(t.replace(\"Z\",\"+00:00\"))).total_seconds()))" 2>/dev/null' | paste -sd" ")
rows=${out%% *}; age=${out##* }
if [ "$small" = 1 ]; then say ok questdb "not run on a <3 GB card; checked at the boat by halos_swap_check.sh"
elif [ "${rows:-0}" -gt 0 ] 2>/dev/null && [ "${age:-99999}" -lt 600 ] 2>/dev/null; then say ok questdb "telegraf cpu rows $rows; newest signalk row ${age} s old"
else say FAIL questdb "cpu rows ${rows:-none}, newest signalk row ${age:-none} s old (want >0 and <600)"; fi

code=$(r "$HOST" "curl -s -m 10 -o /dev/null -w '%{http_code}' 127.0.0.1:8090/v1/health")
[ "$code" = 200 ] && say ok ntfy "health 200" || say FAIL ntfy "http ${code:-none}"

out=$(r "$HOST" "echo \$(curl -sk -m 15 --resolve signalk.$DOMAIN:4430:127.0.0.1 -o /dev/null -w '%{http_code}' https://signalk.$DOMAIN:4430/signalk) \$(openssl s_client -connect 127.0.0.1:443 </dev/null 2>/dev/null | openssl x509 -noout -ext subjectAltName | grep -c signalk.$DOMAIN)")
[ "$out" = "200 1" ] && say ok front "Traefik :4430 -> SignalK 200; device cert has signalk.$DOMAIN" || say FAIL front "http/san: $out (want: 200 1)"

out=$(r "$HOST" 'free -m | awk "/Mem:/{print \$7}"; awk "/SwapTotal/{t=\$2} /SwapFree/{f=\$2} END{print int((t-f)/1024)}" /proc/meminfo' | paste -sd" ")
avail=${out%% *}; swap=${out##* }
[ "${avail:-0}" -ge 150 ] 2>/dev/null && say ok mem "${avail} MB available, ${swap} MB swap used (want >= 150 MB available)" || say FAIL mem "${avail:-?} MB available, ${swap:-?} MB swap used"

out=$(scripts/dns_cutover.sh status 2>&1 | tr '\n' ' ')
[[ "$out" == *"symphony-pi "*"<- current"* && "$out" == *"$NAME "* ]] && say ok dns "$out" || say FAIL dns "$out"

exit $rc
