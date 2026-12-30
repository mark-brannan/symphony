# Plugin test rig: container files

[`scripts/plugin_rig.py`](../../scripts/plugin_rig.py) is the command; its
`--help` has the usage. The design is
[`reference/signalk_plugin_test_rig.md`](../../reference/signalk_plugin_test_rig.md).

`overlay/` replaces files of `signalk/` inside the rig, so nothing a test run
does reaches the outside. `dev/plugin-config-overrides/` is applied first; a
plugin belongs in one of the two, never both.

| File | In the rig | Why |
|---|---|---|
| `security.json` | no users, no secret key | the rig makes its own throwaway login |
| `signalk-postgsail.json`, `signalk-saillogger.json` | off | upload the boat's track to a cloud logbook |
| `signalk-windy-plugin.json` | off | reports weather readings to Windy |
| `venus.json` | off | connects to the Victron system, which can be switched from it |
| `speedtest.json` | off | saturates the line it runs on |
| `signalk-marinetraffic-public.json` | off | scrapes a public web site |
| `signalk-dsc.json` | on, `dscwatchEnabled` off | would report distress calls to dscwatch.com |

A plugin that is off here is loaded but never started, even when it is the one
under test; the verdict says so. To add one, copy its file from
`signalk/plugin-config-data/`, change only what must differ, and drop the
`sops` block and every secret value.
