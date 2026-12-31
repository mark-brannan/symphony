# Start battery: the contract between the HALMET and the plugin

Every start is a load test of the start battery. The HALMET measures it; a
Signal K plugin records and judges it. The two are designed separately
([halmet.md](halmet.md), [plugin.md](plugin.md)) and share only the paths below.

All of them are in the published
[Signal K schema](https://github.com/SignalK/specification), version 1.8.6. A
need that no published path covers stays inside one half.

| Path | Unit | Written by | Means |
|---|---|---|---|
| `electrical.batteries.start.voltage` | V | HALMET | at the battery |
| `electrical.batteries.start.current` | A | HALMET | positive is charging, so cranking is negative; absent until a shunt is fitted |
| `electrical.alternators.main.current` | A | HALMET | alternator output, positive; only if it gets its own shunt |
| `propulsion.main.revolutions` | Hz | HALMET | tells a start that fired from one that did not |
| `propulsion.main.coolantTemperature` | K | HALMET | how cold the engine was |
| `electrical.batteries.start.capacity.stateOfCharge` | ratio | plugin | how full |
| `electrical.batteries.start.capacity.stateOfHealth` | ratio | plugin | 1 is this battery at its baseline: its own early starts at a similar engine temperature |
| `notifications.electrical.batteries.start.capacity.stateOfHealth` | state | plugin | `normal`, `alert` or `warn` |

**State of health** is published with a description that says how it is worked
out: from resistance, against this battery's own early starts. It is not a
capacity test, and a battery already worn when recording begins still starts at 1.

## Names

- **`start` and `main` are the defaults,** and the HALMET firmware already uses
  both. Each half can be set to other names, and both must be set alike.
- **Treat them as permanent once readings are stored.** History, dashboards and
  displays look a reading up by its path. After a rename, old readings stay under
  the old name.

## Invented paths

Neither half needs one. The plugin can publish extras for a display, each off by
default and named in its settings:

| Example | Unit | Means |
|---|---|---|
| `propulsion.main.starterMotor.current` | A | the battery's discharge while cranking, as a positive number; includes any other load on that battery |

## Timing

- **Idle:** voltage and current at the ordinary slow rate.
- **During an attempt:** each value is the mean over 100 ms, ten a second.
  Voltage and current cover the same window, with one timestamp, in one delta.
- **An attempt begins** when the voltage is 0.5 V below its mean over the second
  before (*guess*), or, with a shunt, when discharge passes 100 A (*guess*).
- **It ends** when the voltage has stayed for 2 s above halfway between its lowest
  and its starting level, or after 30 s (*guesses*).
- **Span:** from at least 1 s before it begins until it ends. A failed attempt is
  sent the same way.
- **One definition.** Both halves use these limits, and a change is made in both.
- **Timestamp:** when the sample was taken. Samples may arrive late, in order.
- **Missing is missing.** A value that was not measured is not sent: no zero, no
  estimate.

## Example: one window while cranking

```json
{"updates": [{"timestamp": "2027-01-04T17:20:32.400Z", "values": [
  {"path": "electrical.batteries.start.voltage", "value": 11.5},
  {"path": "electrical.batteries.start.current", "value": -200}
]}]}
```
