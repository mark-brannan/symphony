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
| `propulsion.main.revolutions` | Hz | HALMET | tells a start that fired from one that did not |
| `propulsion.main.coolantTemperature` | K | HALMET | how cold the engine was |
| `electrical.batteries.start.capacity.stateOfCharge` | ratio | plugin | how full |
| `electrical.batteries.start.capacity.stateOfHealth` | ratio | plugin | 1 is this battery at its baseline, its first ten recorded starts |
| `notifications.electrical.batteries.start.capacity.stateOfHealth` | state | plugin | `normal`, `alert` or `warn` |

## Timing

- **Idle:** voltage and current at the ordinary slow rate.
- **During an attempt:** each value is the mean over 100 ms, ten a second.
  Voltage and current cover the same window, with one timestamp, in one delta.
- **Span:** from at least 1 s before the voltage falls to 2 s after it recovers.
  A failed attempt is sent the same way.
- **Timestamp:** when the sample was taken. Samples may arrive late, in order.
- **Missing is missing.** A value that was not measured is not sent: no zero, no
  estimate.

## Example: one window while cranking

```json
{"updates": [{"timestamp": "2027-01-04T17:20:31.400Z", "values": [
  {"path": "electrical.batteries.start.voltage", "value": 11.5},
  {"path": "electrical.batteries.start.current", "value": -200}
]}]}
```
