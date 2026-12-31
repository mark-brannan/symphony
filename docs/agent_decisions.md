# Agent decisions

Append-only. Each entry is a call an agent made in pencil: a default it took
under the one-way-door test, with its undo. Written by `agent-decision`; the
heading is the UTC stamp, so `agent_decisions.md#<stamp>` links one entry.

### 20261008t032150z
- HALPI2 bench rollback = release image Halos-Desktop-Marine-HALPI2-AP_2026-08-20.0.img.xz (the shipped image), not a file-level tar Undo: take a file-level tar of / with docker stopped before the real run ([#92](https://github.com/mark-brannan/symphony/pull/92))

### 20261016t035413z
- firmware imported into symphony firmware/halmet rather than a separate repo (the owner offered symphony; the plan records that SensESP repos under the organisation were a mistake) Undo: move the dir to its own repo ([#98](https://github.com/mark-brannan/symphony/pull/98))

### 20261016t045723z
- Boat-down triage raw diagnostics and the agent transcript go to the private claude_prompts_scratch repo under raw_logs/, linked from the public issue, instead of an age-encrypted 1-day artifact. Undo: Revert to the upload-artifact step of 59270367 and drop the scratch push. ([#99](https://github.com/mark-brannan/symphony/pull/99))

### 20261016t045725z
- A triage run whose diagnostics or agent log cannot be saved to the scratch repo fails the job visibly instead of passing green. Undo: Drop the exit 1 on the missing-log branches; the issue comment still shows what was saved. ([#99](https://github.com/mark-brannan/symphony/pull/99))

### 20261016t060101z
- A Discord notification that fails never fails the watch or the triage: the notifier always exits 0 and prints a warning. Undo: run the notifier with check=True and let a Discord or gh failure fail the step ([#112](https://github.com/mark-brannan/symphony/pull/112))

### 20261016t060106z
- One Discord message per outage, edited in place, embed only, mentions disabled; the shared channel sees four edits, not four posts. Undo: post a fresh message per event and drop the marker on the issue ([#112](https://github.com/mark-brannan/symphony/pull/112))

### 20261016t060109z
- The Discord message id is stored on the public GitHub issue body as an HTML comment marker; it identifies a message, not a credential. Undo: keep the id in the workflow run or a scratch-repo file instead ([#112](https://github.com/mark-brannan/symphony/pull/112))

### 20261117t212703z
- Moved all 44 tracked files (not just the 35 counted) to state/symphony/ in the state repo Hook now writes to state repo (SYMPHONY_STATE_DIR or ~/claude_prompts_scratch/state/symphony), silent if absent Dropped CLAUDE.md direct-to-main privilege for the old path Left dangling path mentions in reference docs and ansible comments Undo: revert the commit ([#79](https://github.com/mark-brannan/symphony/issues/79)) (no PR, branch claude/symphony-state-out)

### 20261117t212818z
- Test-rig design doc lives in reference/ (design rationale per CLAUDE.md), not docs/ Undo: move the file ([#162](https://github.com/mark-brannan/symphony/pull/162))

### 20261117t212833z
- Test rig state is a named volume seeded from an image, no host bind mounts, following the grafana bake pattern Undo: edit the design doc ([#162](https://github.com/mark-brannan/symphony/pull/162))

### 20261117t212846z
- Test rig overlay applied by copy into the seed tree, not single-file mounts, so admin-UI saves work Undo: edit the design doc ([#162](https://github.com/mark-brannan/symphony/pull/162))

### 20261117t212854z
- Test rig blanks sops-named fields from git objects rather than decrypting; it holds no age key Undo: edit the design doc ([#162](https://github.com/mark-brannan/symphony/pull/162))

### 20261117t212901z
- Test rig verdict is a two-pass per-plugin diff, released vs PR, on the same seed Undo: edit the design doc ([#162](https://github.com/mark-brannan/symphony/pull/162))

### 20261117t212909z
- PR 162 Refs #63 rather than Closes: seven design-level questions remain the owner's Undo: edit PR body to Closes #63 ([#162](https://github.com/mark-brannan/symphony/pull/162))

### 20261118t043827z
- Alt not charging: alternator under 13.0 V for 30 s while RPM > 0 Undo: change 13.0f / 30 in the OLED alert loop ([#163](https://github.com/mark-brannan/symphony/pull/163))

### 20261118t043831z
- Err covers oil pressure, alternator and low memory; not reset or Signal K link Undo: edit err_alert in the OLED alert loop ([#163](https://github.com/mark-brannan/symphony/pull/163))

### 20261120t030309z
- lux rev 10: collar 36->48, bar notches open aft, tip 52x18, window 4 mm above joint, flat flange pocket, M3 inserts throughout ([#173](https://github.com/mark-brannan/symphony/pull/173))

### 20261120t231255z
- Always-on breaker stays and feeds the small fuses for Cerbo, bilge pumps and monitoring Inverter disconnect drawn as a second m-Series switch after the fuse Negative bar has one return stud per load, eight in all Undo: edit build() in house-bank-busbar-board.py and regenerate ([#174](https://github.com/mark-brannan/symphony/pull/174))

### 20261120t231406z
- IMU research README: bench experiments stay in symphony; driver trials and the board go to workshop when they start Undo: edit research/imu-mag/README.md ([#175](https://github.com/mark-brannan/symphony/pull/175))

### 20261120t232636z
- Battery leads enter at the top edge so the unswitched leads can leave the bottom Class T holder drawn 100 x 40 mm with the cable on the fuse studs, a guess until the part is named Undo: edit build() in house-bank-busbar-board.py and regenerate ([#174](https://github.com/mark-brannan/symphony/pull/174))

### 20261121t024917z
- Spare hole on the unswitched bar costs 1 in of board width Unswitched bar drawn passing under the master switch body; not checked against the part Positive board drawn 22 x 9.5 in, shorter than the 10 in before Undo: set SPARE = 0 and BOARD_W back 25.4 in house-bank-busbar-board.py ([#174](https://github.com/mark-brannan/symphony/pull/174))

### 20261121t025455z
- Breakers drawn on their sides, input right, lead leaving the left edge Inverter breaker drawn with its rating open, not 60 A Undo: swap breaker_side for breaker in house-bank-busbar-board.py ([#174](https://github.com/mark-brannan/symphony/pull/174))

### 20261121t050644z
- Drawing takes the shunt at the far end of the negative bar, of the C4b arrangements Undo: move the shunt back left and add a return strap from the far end (C4b second option) ([#174](https://github.com/mark-brannan/symphony/pull/174))

### 20261121t073959z
- chart-table cabinet sheet: a bold outline marks a box drawn to measured size chart-table cabinet sheet: the V/A meter gets its own legend colour, metering chart-table cabinet sheet: one measured lever terminal takes the first 54 mm of the dashed rail 2 placeholder, the rest stays TBD chart-table cabinet sheet: measured parts drawn centred on the rail's height Undo: revert e913986 ([#181](https://github.com/mark-brannan/symphony/pull/181))

### 20261122t101536z
- Homes for the 3D maps: research/nav-desk/ and research/shower-sump/; single-file fit-four-planner.html bundle left out as a duplicate Undo: move the folders in a follow-up PR ([#184](https://github.com/mark-brannan/symphony/pull/184))

### 20261201t091000z
- heartbeat data-age line reports only and never trips /fail; the card asks to carry the age, not to alarm on it Undo: add a staleness threshold to reasons in boat-heartbeat ([#192](https://github.com/mark-brannan/symphony/pull/192))

### 20261212t135411z
- chrony N2K refclock delay 0.2 precision 1e-1 (NMEA-grade), offset left 0 until a boat run measures bias Undo: edit n2k.conf ([#199](https://github.com/mark-brannan/symphony/pull/199))

### 20261212t135417z
- n2k bridge uses python3-websockets from apt rather than a hand-rolled websocket client Undo: drop the apt task and write a stdlib client ([#199](https://github.com/mark-brannan/symphony/pull/199))

### 20261215t150702z
- SignalK container oom_score_adj -300, matching --avoid's weight Undo: set oom_score_adj in host/halos/signalk-healthcheck-override.yml ([#202](https://github.com/mark-brannan/symphony/pull/202#discussion_r4930660141)) ([#202](https://github.com/mark-brannan/symphony/pull/202))

### 20261225t013203z
- The Bluetooth check's Ansible role is named ble_check and runs right after host_files Undo: revert the PR ([#214](https://github.com/mark-brannan/symphony/pull/214))

### 20261225t015552z
- fail2ban never bans the hotspot 10.42.0.0/24, fe80::/10 and Tailscale IPv6 too fail2ban role tagged fail2ban only, no 'never' tag, no verify tasks ([#215](https://github.com/mark-brannan/symphony/pull/215))

### 20261225t020505z
- symphony#215: declare the duplicated LAN ranges in the PR body instead of sharing them between sshd.local and clock/symphony.conf Undo: template both files from one group_vars list ([#215](https://github.com/mark-brannan/symphony/pull/215))

### 20261225t023956z
- Added github.event.issue.draft beside the draft test so a comment on a draft stops in the caller ([#217](https://github.com/mark-brannan/symphony/pull/217))

### 20261226t063513z
- Secret key named boater_education_card_number, stored as a string Undo: rename the key with sops ([#219](https://github.com/mark-brannan/symphony/pull/219))

### 20261226t181316z
- Named the new Ansible role hourly_sync, run right after ble_check Undo: rename the role ([#221](https://github.com/mark-brannan/symphony/pull/221))

### 20261226t182446z
- Guarded the restart handlers under --check too, not only the enable tasks, since a first-time check run still failed in them ([#222](https://github.com/mark-brannan/symphony/pull/222))

### 20261226t185029z
- The role is named journald and runs right after hourly_sync, so after host_files Undo: revert the PR ([#223](https://github.com/mark-brannan/symphony/pull/223))

### 20261227t212615z
- a failed tailnet rename stops the play, as the failed delete beside it does Undo: drop the assert ([#229](https://github.com/mark-brannan/symphony/pull/229))

### 20261227t232125z
- install.sh prints a warning and exits 0 when any RESTART unit fails to restart; telegraf is the only one journald role: a failed journalctl --flush is shown and ignored, not fatal Undo: revert the PR ([#232](https://github.com/mark-brannan/symphony/pull/232))

### 20261229t015300z
- Switch off signalk-doctor and signalk-container in the committed Signal K config, per the 12-15 parked-plugin report Undo: set both enabled flags back to true (no PR, branch main)

### 20261229t020423z
- the Navigation map uses OpenStreetMap tiles, since Grafana's default map now needs an API key Undo: revert the basemap line in scripts/build_dashboards.py ([#235](https://github.com/mark-brannan/symphony/pull/235))

### 20261229t020436z
- Heel on the Navigation dashboard is a coloured number instead of a dial Undo: revert the Heel entry in scripts/build_dashboards.py ([#235](https://github.com/mark-brannan/symphony/pull/235))

### 20261230t052258z
- The plugin test rig keeps five outward plugins and the Victron one off (postgsail, saillogger, windy, marinetraffic, speedtest, venus) and turns off signalk-dsc's outside reporting; none is pointed at a sink yet Undo: delete that plugin's file under dev/plugin-rig/overlay (https://github.com/mark-brannan/symphony/blob/main/reference/signalk_plugin_test_rig.md) (no PR, branch main)

### 20261230t052313z
- The plugin test rig uses the dev stack's server image, signalk/signalk-server:latest, and symphony main as the baseline Undo: pass --server-image, or change its default in scripts/plugin_rig.py (https://github.com/mark-brannan/symphony/blob/main/reference/signalk_plugin_test_rig.md) (no PR, branch main)

### 20261230t062103z
- Raise only the two floors that sat below the versions the 12-26 report picked: Freeboard 3.6.1, PostgSail 0.6.1 Undo: put ^3.4.1 and ^0.6.0 back in signalk/package.json (https://github.com/mark-brannan/claude_prompts_scratch/blob/main/state/global/research/2026-12-26-boat-questions-stale-data-plugin-majors.md) (no PR, branch main)

### 20261230t063013z
- The two boat pins wait for the dock test; the pins file lists versions proven on the card Undo: add signalk-postgsail 0.6.1 and @signalk/freeboard-sk 3.6.1 to host/halos/signalk-plugin-pins.txt now ([#239](https://github.com/mark-brannan/symphony/pull/239))

### 20261230t063020z
- signalk-noaa-weather patch: a blank Notification States means filter by the vessel's position, so no new setting, and the MD default is removed Undo: add a separate on/off setting ([#240](https://github.com/mark-brannan/symphony/pull/240))

### 20261230t063025z
- signalk-noaa-weather patch: also keeps alerts NWS has updated, as a second patch file, since position filtering without it could hide a live warning Undo: delete 0002-keep-updated-alerts.patch and its test ([#240](https://github.com/mark-brannan/symphony/pull/240))

### 20261230t074035z
- The rtc role fails, rather than only reporting, on a flat coin cell; it runs last Undo: change the assert to a debug message ([#241](https://github.com/mark-brannan/symphony/pull/241))

### 20261230t074041z
- The rtc role is switched on per computer with rtc_builtin, as front_door_cert is Undo: drop the variable and the when ([#241](https://github.com/mark-brannan/symphony/pull/241))

### 20261230t095815z
- last-gasp ping goes to healthchecks /log, not /fail, so a paused check stays paused Undo: change the suffix in boat_power.py ([#245](https://github.com/mark-brannan/symphony/pull/245))

### 20261230t161429z
- specs.md tank capacities: fuel 90 and water 135 gal (flyer and 1982 brochure), not the spec sheet's 100 and 100+ Undo: edit two lines in reference/specs.md ([#249](https://github.com/mark-brannan/symphony/pull/249))

### 20261231t074909z
- Added a light-ink version of the 38T drawing for dark dashboards Undo: delete images/hc38t-music-transparent-light.svg ([#258](https://github.com/mark-brannan/symphony/pull/258))

### 20261231t091545z
- Measured in the `dashboards` job, the only one running Python unit tests. ([#259](https://github.com/mark-brannan/symphony/pull/259))

### 20261231t091549z
- All Python outside tests and `intermediate_files/` counts, run or not. ([#259](https://github.com/mark-brannan/symphony/pull/259))

### 20261231t115854z
- HALMET test pulse kept but moved to GPIO 14 and off by default, not deleted Undo: uncomment ENABLE_TEST_OUTPUT_PIN ([#260](https://github.com/mark-brannan/symphony/pull/260))

### 20261231t215557z
- HALMET A1: send every reading during a dip, one per 500 ms otherwise Undo: drop DipGateTransform in main.cpp ([#261](https://github.com/mark-brannan/symphony/pull/261))

### 20261231t215601z
- HALMET ADS1115 runs at 860 samples a second on all four inputs Undo: remove the setDataRate line ([#261](https://github.com/mark-brannan/symphony/pull/261))
