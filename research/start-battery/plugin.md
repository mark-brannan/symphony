# Start battery: the plugin

Design for a small custom Signal K plugin. It meets the HALMET only at the paths
in [contract.md](contract.md). Limits marked *guess* are starting points, to be
replaced by the battery maker's figures and this engine's own starts.

## Why a custom plugin

`signalk-derived-data` (read at 1.49.0) turns current values into other current
values. Its calculations are a fixed list, and it saves only its settings. This
job needs memory of past starts.

## What it does with an attempt

1. **Detect** an attempt by the limits in [contract.md](contract.md#timing).
2. **Collect** the span given there, by sample timestamp, not arrival time.
3. **Summarise** into one record, and write it.
4. **Judge** against this battery's own baseline, and publish.

One record, with sample values:

```json
{"v": 1, "at": "2027-01-04T17:20:30.900Z", "battery": "start",
 "source": "symphony-halmet",
 "restVoltage": 12.7, "restedFor": 61200, "minVoltage": 11.2,
 "crankVoltage": 11.5, "crankCurrent": -200, "duration": 1.8,
 "fired": true, "coolantTemperature": 288.2,
 "resistance": 0.006, "samples": [[0, 12.7, -1], [100, 12.7, -1]]}
```

`samples` holds the whole burst, so a better formula can be run over old starts.
Times are in seconds, except sample offsets, which are milliseconds after `at`.

`crankVoltage` and `crankCurrent` are the means of the samples from 300 ms after
the attempt begins until the engine fires, or until the attempt ends if it never
does. `minVoltage` is the lowest sample. Each sample is offset, volts, amps; without
a shunt the amps are `null`.

## Settings

| Setting | Default |
|---|---|
| Battery and engine names | `start`, `main` |
| Input paths | those in [contract.md](contract.md) |
| Invented paths | none; each is turned on by giving it a name |
| Battery installation date | empty |
| Every limit marked *guess* | the value given here |

## The measures

| Measure | From | Use |
|---|---|---|
| Resistance | (rest V − crank V) ÷ (rest A − crank A), skipping the first 300 ms of motor inrush | the health figure |
| State of health | baseline resistance ÷ resistance now, capped at 1 | screen and alarm |
| State of charge | resting voltage after 4 h without charge or start (*guess*); charging is voltage above 13.2 V (*guess*) until a shunt gives current, then counted from current between rests | screen |
| Amps available to 9.6 V | (rest V − 9.6) ÷ resistance | in the record only; no published path |
| Seconds to fire | attempt duration | in the record; a rise can also mean fuel or compression |

Without a shunt there is no resistance, so **state of health is not published**.
Attempts are still recorded, with the voltage dip and duration.

**Baseline:** cold raises resistance, so each start is compared only with starts
at a similar engine temperature. Its baseline is the median resistance of this
battery's first ten fired starts within 10 K (*guess*) of its coolant
temperature, taken only from its first 12 months (*guess*), which covers every
season. A temperature first met after that is recorded, not judged: an aged
battery must not become its own baseline. The 12 months run from the installation
date, or from the first recorded start if none is entered. A new installation date
starts a new baseline and keeps the old records.

**Too few to compare:** with fewer than five such starts (*guess*), or no coolant
temperature, the start is recorded but not judged. State of health and its
notification stay as they were, so the first cold morning neither raises an
alarm nor clears one.

| State of health | Same as | Notification | Plan |
|---|---|---|---|
| above 0.80 | | `normal` | none |
| 0.67 to 0.80 | resistance up 25% | `alert` | load test it |
| below 0.67 | resistance up 50% | `warn` | replace it |

Two judged starts in a row must agree before the state changes. These limits are
*guesses*.

## Not losing the data

- **One append-only file**, `starts.jsonl`, one line per attempt, in the
  directory the server gives the plugin (`app.getDataDirPath()`). Nothing
  rewrites it.
- **On disk before published.** The line is flushed to the card first.
- **A torn last line**, from power lost mid-write, is skipped on load and
  reported. Earlier lines are untouched.
- **No duplicates.** An attempt is identified by its battery and the timestamp of
  its first sample, so a resent burst is recognised. The source is recorded but is
  not part of the identity: it is the device's name, and a replacement device may
  have another.
- **Everything else is derived.** Baseline, health and charge are recomputed
  from the file at startup.
- **An unwritable file is an error**, shown as the plugin's status in the admin
  page. The plugin does not carry on quietly.
- **InfluxDB is a second source** (*guess*). The `signalk` bucket is designed to
  hold voltage and current at full rate for 90 days; the retention on the boat is
  unchecked and the repo's own settings disagree.

A start while the server is down is recorded only if the HALMET can hold the
burst and send it later. [halmet.md](halmet.md) answers that.

## Tests, before it goes near the boat

Recorded bursts are replayed with no server and no engine: a good start, a failed
one, two attempts 3 s apart, no current, late samples, the same burst twice, a
torn last line, and a windlass-sized dip that is not a start.

## Open

- **What else loads this battery?** A dip without revolutions could be another
  load, not a failed start.
- **Backup of `starts.jsonl`** off the boat is not settled.
- **Revolutions while cranking** are unknown until the sender is identified, so
  the speed that counts as fired is too.
