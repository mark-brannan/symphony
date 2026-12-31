# Start battery: the plugin

Design for a small Signal K plugin. Why it exists and what it must do is in
[requirements.md](requirements.md). It meets the HALMET only at the paths in
[contract.md](contract.md). Limits marked *guess* are settings, to be replaced by
recorded starts.

`signalk-derived-data` (read at 1.49.0) turns current values into other current
values and saves only its settings. This job needs memory of past starts.

```mermaid
flowchart LR
  A[You enter] --> D
  M[Measured] --> S[(One stored line<br/>per start attempt)]
  S --> D[Calculated]
  D --> K[Published and shown]
```

A **start attempt** runs from the starter engaging until the voltage recovers. It
includes the second before, and it counts whether or not the engine fires. One press
of the starter button is normally one attempt.

![Simulated volts and amps through one start attempt, with the stored and averaged spans shaded](start-attempt.svg)

*Simulated from guesses by [start_attempt_model.py](start_attempt_model.py) to show the
whole span. A measured start is [further down](#how-samples-become-one-number).*

## What you enter

| Input | Unit | |
|---|---|---|
| Each start battery, and the engine it starts | names, picked from those on the server | required |
| CCA | A | optional |
| MCA | A | optional |
| Date the battery was fitted | date | optional; a new date starts a new baseline |

## What is measured

| Measured | Unit | How often |
|---|---|---|
| Battery voltage and current | V, A | a pair every 2 ms, always |
| Lowest voltage | V | once per attempt, from the fast samples (*proposed*) |
| Engine revolutions | Hz | ordinary rate; says whether it fired |
| Coolant temperature, and battery temperature if fitted | K | ordinary rate |

Without a shunt there is no current, so no resistance and no state of function.

**Rolling window.** Sampling never stops. The last second or more is always held, so
when a start is detected the record already has the zero before it and the inrush
itself. It runs on past the release, where the current is cut off.

**How much is kept.** Every 2 ms pair around the inrush and the release, and 20 ms
averages for the rest. "Around" is from 50 ms before to 250 ms after each (*guess*).

**Why 2 ms.** On recorded car starts the inrush rose in about 2 ms and stayed above half
its peak for about 44 ms. This is what a chip that reads voltage and current in turn
would have seen:

| One pair every | Share of the true peak current, typical | Lowest voltage reads too high by, typical |
|---|---|---|
| 1 ms | 99% | 0.02 V |
| 2 ms | 98% | 0.06 V |
| 4 ms | 96% | 0.15 V |
| 20 ms | 74% | 0.85 V |
| 100 ms | 39% | 1.97 V |

The recordings end after half a second, so how fast the release needs is unknown. The
voltage spike as the starter's solenoid coil switches off is probably too short and too
far from the battery to appear at all.

## What is stored

One line of JSON per attempt, added to the end of `starts.jsonl` in the directory the
server gives the plugin.

```json
{"v": 1, "at": "2027-01-04T17:20:30.900Z", "battery": "starter", "engine": "main",
 "source": "symphony-halmet", "fired": true, "restedFor": 61200,
 "coolantTemperature": 288.2, "batteryTemperature": null, "lowestVoltage": 9.6,
 "samples": [[0, 12.75, -2], [20, 12.75, -2]]}
```

Each sample is milliseconds after `at`, volts, amps. The spacing is 2 ms around the
inrush and the release, and 20 ms elsewhere. Current is negative while
cranking, as the schema requires for a battery. Current and temperatures are `null` when
not measured.

- **Why JSON.** It can be read by eye, added to safely, and a line cut short by a
  power loss spoils only itself. A 5 s attempt is about 11 KB and a 30 s one about 33 KB
  (calculated), so a thousand starts come to some tens of megabytes at most. A compact
  format such as CBOR would save too little to matter.
- **Written before published,** and never rewritten. Everything else is recalculated
  from it.
- **Identity** is the battery's name and the time of the first sample. It only
  matters if the same attempt arrives twice: it is then stored once.
- **An unwritable file is an error** on the plugin's status, never silent.

## What is calculated

| Result | From | Unit |
|---|---|---|
| Resting voltage | the second before the starter engages | V |
| Cranking voltage and current | the settled part: 0.3 s in, until the voltage starts to recover | V, A |
| Peak current | samples | A |
| Cranking time | samples | s |
| Internal resistance | slope of volts against amps (*proposed*) | ohm |
| Resistance against early starts | median of recent counted starts ÷ median of the early ones, as [below](#which-starts-count) | ratio |
| Resistance against the rating | today ÷ the value implied by CCA or MCA; approximate | ratio |
| Charge | rested voltage, then amps used | ratio |
| **State of function** | resting V − resistance × usual peak A | V |
| Cranking time left | the fall in state of function across a run of attempts | s |

Checked on the measured start below: 12.4 V − 0.0052 Ω × 820 A = 8.1 V, against a
measured 8.0 V.

### How samples become one number

Tried on 83 recorded starts of one car, a 2015 Toyota Camry with a flooded battery
([source][bbdata]). The volts are uncalibrated, so compare the methods, not the values.

![Measured volts and amps through one car start, with the true lowest point, the 100 ms averages and the averaged span](measured-start.png)

| Way of working out resistance | Typical | Varies from start to start by |
|---|---|---|
| Resting to lowest voltage, over the amps at that moment | 5.2 mΩ | 3.3% |
| Slope of volts against amps, across the settled part | 5.2 mΩ | 4.4% |
| Resting to cranking voltage: mean | 8.4 mΩ | 5.7% |
| The same, 10% trimmed mean | 8.5 mΩ | 5.8% |
| The same, median | 8.6 mΩ | 5.5% |

- **Mean, trimmed mean or median: no real difference.** The trimmed mean is still a
  fair choice for the cranking voltage and current shown on screen.
- **The two better methods agree with each other** and vary less. The other three read
  about 60% higher, because a battery also loses some voltage that doesn't depend on
  the amps. Pick one method and keep it: a baseline from one can't judge another.
- **The variation includes real change** in charge and temperature between starts, so
  the true error is smaller.
- **The lowest point lasts a few milliseconds.** This start touched 8.0 V at 820 A; its
  first 100 ms average shows 9.8 V.

How fast must the samples be?

| Each sample averages | Slope varies by | Lowest voltage seen (typical) |
|---|---|---|
| 0.26 ms | 4.4% | 8.15 V |
| 9 ms | 4.5% | 8.89 V |
| 20 ms | 4.5% | 9.05 V |
| 100 ms | 11.8% | 9.93 V |

So the 20 ms averages are fast enough for the slope, and the 2 ms pairs are there for
the inrush.

*Proposed:* work out resistance from the slope, over the 20 ms averages. The slope needs no
resting voltage, so it may also work on a battery that hasn't rested; that is untested.
A marine diesel cranks more slowly and may differ.

**Bounds.** The 5th and 95th percentiles of the settled part are kept as the range
shown around the average: here 10.2 to 11.1 V and 141 to 287 A.

[bbdata]: https://github.com/chrismalson1108/BatteryBuddy_MobileApp

### Which starts count

A figure is recalculated from scratch at every attempt and compared with the fixed
baselines, never with the attempt before.

| Situation | Resistance against baseline | State of function |
|---|---|---|
| Rested 4 h or more (*guess*) and 70% charged | counts | updated |
| Again after 5 minutes, or an hour | recorded, does not count | updated |
| Next day, rested and charged | counts | updated |
| Low on charge | recorded, does not count: it looks like wear | updated |
| Cranks well, never fires | counts, if rested | updated |
| Cranked again and again | only the first counts; the rest show the battery being run down | updated, and falling |
| Recharged, or a bad battery post cleaned | the next counted starts read better, with nothing to reset | updated |
| Starter drags | normal resistance with high current points at the starter | updated |

The published comparison is the median of the last several starts that counted, at
least three (*guess*), at a similar battery temperature (within 10 K, *guess*), or coolant
temperature where either start has no battery reading. Early starts are the first ten
that counted, from the first 12 months only (*guesses*), so an aged battery can't become
its own baseline.

## What the evidence says

Published findings that support or limit this design. None is from a marine diesel.

| Finding | What it means here |
|---|---|
| Correcting for coolant temperature did not help; an estimate of battery and starter temperature cut scatter by 35% ([GM][gm-phm]) | Coolant is a poor stand-in. A battery temperature sensor is worth having; after a long rest the two should be close (*guess*) |
| Low charge raises resistance: 100% to 60% charge added 10% on a healthy battery and 81% on a worn one ([truck study][truck]) | Only charged starts count |
| One worn battery showed no rise in resistance at full charge and 30 °C ([truck study][truck]) | Resistance alone can miss wear |
| Of 800 AGM starter batteries, 48% failed on capacity and 12% on cranking ([Battery University][bu905]) | A battery can crank well and still be worn out. Charge and cranking time matter as much as resistance |
| One battery never dipped below 9.96 V before the week it failed ([Hyun 2016][hyun]) | A fixed "won't start" voltage can give no warning. The change from its own early starts must be shown beside it |
| Three cylinders at 250 rpm pass about 6 compressions a second (calculated) | Ten samples a second is too slow to follow them. The mean survives; the slope and the percentiles need the faster samples |

[gm-phm]: https://papers.phmsociety.org/index.php/phmconf/article/download/340/phmc_18_340
[truck]: https://webthesis.biblio.polito.it/15865/1/tesi.pdf
[bu905]: https://batteryuniversity.com/article/bu-905b-knowing-when-to-replace-a-starter-battery
[hyun]: https://vtechworks.lib.vt.edu/bitstream/handle/10919/71796/Hyun_JH_T_2016.pdf

## What it publishes

Every name below is on by default and a setting. **The names are deferred,** so treat
them as placeholders. `…` is
`electrical.batteries.<id>.cranking`.

| Path | Unit | Lost if off |
|---|---|---|
| `….stateOfFunction` | V | the main figure and its warning |
| `….voltage`, `….current` | V, A | the last start's own readings |
| `….lowestVoltage`, `….peakCurrent` | V, A | the inrush and how deep the dip went; useful when sizing fuses, cables and switches |
| `….resistance` | ohm | the graph over the years |
| `….resistanceVsEarly`, `….resistanceVsRated` | ratio | how worn it is |
| `….timeRemaining` | s | the countdown during repeated tries |

Two things the server requires of the plugin:

- **It sends each new path's unit and description itself.** The server knows them only
  for schema paths.
- **It publishes again at startup,** from its file, each value stamped with the time of
  the start it came from, so its age shows. The server drops a plugin's values when the
  plugin stops.

Charge goes to the schema's own `capacity.stateOfCharge`. `ohm` and `ratio` are both
in the [schema's list of units](https://github.com/SignalK/specification/blob/v1.8.6/schemas/definitions.json#L87).

## What the dashboard shows

- **Main:** state of function in volts, against the "won't start" limit, with the
  time of the start it came from.
- **Beside it:** last cranking voltage and current, resistance and both comparisons,
  charge.
- **During repeated tries:** cranking time left.

## When it warns

On screen, without sound, when state of function nears the limit (*guess*):

- **at rest,** while something drains the battery and it can still start;
- **before shutdown.** The alternator hides the resting voltage while the engine
  runs, so this one relies on the charge estimate.

During repeated tries it says when to stop and look for the fault. It never prevents
a start. Whether any of this should ever sound is left open.

## Before the shunt

A score from voltage alone could work from the first day, as
[BatteryMonitor](prior-art.md) does. It would be a separate figure with its own
baseline. *Proposed, not agreed.*

## Tests, before it goes near the boat

Recorded or simulated bursts are replayed with no server and no engine: a good start,
a failed one, ten in a row, two attempts 3 s apart, no current, late samples, the same
burst twice, a line cut short, and a windlass-sized dip that is not a start.

## Open in this design

- **Two engines on one battery.** Revolutions show which one started. If neither did,
  nothing yet says which one was cranked. The usual peak current is also different for
  each engine, so state of function needs its own figure for each.
- **What else loads this battery?** A dip without revolutions could be another load.
- **Backup of `starts.jsonl`** off the boat.
- **What revolutions count as fired** is unknown until the sender is identified.
- The owner's open questions are in [requirements.md](requirements.md#open).
