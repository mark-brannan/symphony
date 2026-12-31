# Start battery: what already exists

Searched 2026-12-30, for [symphony#252](https://github.com/mark-brannan/symphony/pull/252)
(the plugin) and [symphony#254](https://github.com/mark-brannan/symphony/pull/254)
(the HALMET). Code was read, none was run.

**Cranking health has been built, for cars. Nothing found does it for Signal K,
and nothing drops into a Signal K plugin.** What we can borrow is one short
scoring formula and a set of rules.

## What to borrow

| Source | Take | Form |
|---|---|---|
| [BatteryMonitor][bm], ESP32 firmware, voltage only | The start score, [`main.cpp` lines 1502–1561][bm-score] | About 60 lines of C++ to rewrite in the plugin. MIT, so keep its notice |
| [BatteryBuddy][bb], ESP32 and phone app, voltage and current | Its rules for which starts to trust | Method only. Its MIT file names only Expo, the app framework, and its [firmware][bb-fw] shows no licence |
| Virginia Tech theses, [Kerley 2014][kerley] and [Hyun 2016][hyun], voltage and temperature | Comparing the first two voltage dips of a start, sampled at 200 Hz | Method only. Read by a sub-agent, not checked again |

All three are thinly proven: the two projects are months old, by one or two
authors, and the theses rest on small laboratory ageing tests. None used a marine
diesel.

## The voltage-only score

Each start begins at 100 and loses points against the battery's own first 20
starts (their median; scoring begins after 5):

| Compared with those starts | Points lost | At most |
|---|---|---|
| Dip 10% deeper | 10 | 40 |
| Low for twice as long | 10 | 20 |
| 0.3 V short of the starting voltage 6 s later, if not yet charging | 10 | 20 |
| Lowest voltage under 8.8 V | score capped at 35 | |

The verdict is the median of the last five: 70 and up is good, 40 to 69 weak,
below that replace. It learns the battery's own change with temperature after 10
starts spanning 10 °C.

## What this suggests for the design

1. **Health could be published before the shunt.** The draft publishes none
   without current. This score needs only voltage. On the HALMET's A1 input it
   would also move with wear in the negative cable, so it needs its own name and
   must not share a baseline with the resistance figure.
2. **Keep each start's true lowest voltage.** Our 100 ms means flatten it:
   BatteryBuddy measured the inrush at about 16 ms. BatteryMonitor watches 5 ms
   steps, the theses 5 ms samples. A1 is planned at 250 samples a second (4 ms),
   so the HALMET could send the minimum, but the contract has no path for it.
3. **Judge only charged, rested starts.** A half-flat battery has higher
   resistance without being worn. BatteryBuddy requires 70% charge and above 0 °C,
   and takes its headline from starts after 8 h of rest. The draft has no charge
   gate.
4. **Use the median of several starts.** BatteryBuddy saw resistance spread 6% over
   four starts in one day, and uses up to 10 starts, at least 3. The draft
   changes state on two in a row.
5. **The draft's limits look reasonable.** It warns at 0.80 and 0.67 of baseline;
   BatteryBuddy uses 0.80 and 0.65, which it calls industry practice.
6. **Alternating voltage and current is probably fine for us.** BatteryBuddy
   insists on reading both at once because it measures during the inrush, where
   current moves about 200 A per millisecond. The INA228 reads them about 1 ms
   apart, but the draft skips the first 300 ms and averages the steadier cranking
   after it. BatteryBuddy's firmware also computes a figure that way, from 150 to
   400 ms, though its health score doesn't use it. This is reasoning, not a
   measurement.

## Working tools, if we didn't build

| Option | Gives | Falls short |
|---|---|---|
| BatteryMonitor on its own ESP32 | Score, trend, replacement forecast; sends results by MQTT | Voltage only; captures a start only while awake; needs a bridge to Signal K |
| BM6 Bluetooth monitor with [bm6-pro][bm6] | Saved 100 Hz voltage curves; normal, low or degraded | Voltage only; needs Home Assistant; holds one start until it is read |

## How sure

- **No Signal K plugin on npm does this: high.** The code of 772 of 782 packages
  was searched for cranking terms. The 10 largest had only their READMEs read.
- **Nothing on boat networks: moderate.** The Argus Battery Bug, a standalone
  display, tested every start; whether it is still sold is unconfirmed. Victron's
  SmartShunt low-starter-voltage alarm needs more than 10 s, so it misses a start.
  Manuals from Simarine, CZone, Mastervolt, Maretron and Actisense went unread.
- **Sold for vehicle fleets, closed:** Geotab and Samsara.

[bm]: https://github.com/rannorandmaa/BatteryMonitor
[bm-score]: https://github.com/rannorandmaa/BatteryMonitor/blob/38a9359ed64252c91314f976ca24db43f1ee2eae/src/main.cpp#L1502-L1561
[bb]: https://github.com/chrismalson1108/BatteryBuddy_MobileApp/blob/0bb5f87170ca1e68b0f943d7972909066589742e/src/domain/sohEstimation.ts
[bb-fw]: https://github.com/LukeVoelker/Senior-Design-2336-BatteryBuddy/blob/9ef6027c17478181070f19dbd1315001dc3a98c2/src/CrankAnalysis.h
[kerley]: https://vtechworks.lib.vt.edu/server/api/core/bitstreams/94e0a79c-4635-4691-aad1-10d76b37c45a/content
[hyun]: https://vtechworks.lib.vt.edu/server/api/core/bitstreams/40951d86-2c48-477d-8733-42d1a0c3259e/content
[bm6]: https://github.com/ilVolpi/bm6-pro
