# Start battery: the contract between the HALMET and the plugin

Every start is a load test of the start battery. The HALMET measures it; a
Signal K plugin records and judges it. The two are designed separately
([halmet.md](halmet.md), [plugin.md](plugin.md)) and share only the paths below.

Every one is defined in the [Signal K schema][spec], version 1.8.6. The last column
quotes the schema and links the entry. `starter` and `main` are this boat's names;
see [Names](#names).

| Path | Unit | Written by | Means here | Schema entry |
|---|---|---|---|---|
| `electrical.batteries.starter.voltage` | V | HALMET | at the battery | [voltage][s-volt] |
| `electrical.batteries.starter.current` | A | HALMET | cranking is negative; absent until a shunt is fitted | ["+ve = charging"][s-amp] |
| `electrical.alternators.main.current` | A | HALMET | alternator output; only if it gets its own shunt | ["flowing out (+ve)"][s-amp] |
| `propulsion.main.revolutions` | Hz | HALMET | tells a start that fired from one that did not | ["x60 for RPM"][s-rev] |
| `propulsion.main.coolantTemperature` | K | HALMET | how cold the engine was | [coolant temperature][s-cool] |
| `electrical.batteries.starter.capacity.stateOfCharge` | ratio | plugin | how full | ["1 = 100%"][s-soc] |

The plugin does not write `stateOfHealth`. The Signal K server describes it as
["capacity the battery has now compared with when it was new"][server-soh], and we
measure resistance, not capacity.

[spec]: https://github.com/SignalK/specification/tree/v1.8.6/schemas
[s-volt]: https://github.com/SignalK/specification/blob/v1.8.6/schemas/groups/electrical.json#L56
[s-amp]: https://github.com/SignalK/specification/blob/v1.8.6/schemas/groups/electrical.json#L107-L109
[s-soc]: https://github.com/SignalK/specification/blob/v1.8.6/schemas/groups/electrical.json#L418-L422
[s-rev]: https://github.com/SignalK/specification/blob/v1.8.6/schemas/groups/propulsion.json#L36-L40
[s-cool]: https://github.com/SignalK/specification/blob/v1.8.6/schemas/groups/propulsion.json#L66-L70
[server-soh]: https://github.com/SignalK/signalk-server/blob/054b5fe443444d59dcb6e1bc8c019a5120eccc24/packages/path-metadata/src/electrical.ts#L333-L337

## Names

- **The schema fixes the path and leaves the name to each boat.** A
  battery is ["keyed by instance id"][s-bat] and an engine is ["named by a unique
  name within this vessel"][s-eng]: any letters and digits. It reserves no name for
  a start battery.
- **The names are settings, `starter` and `main` by default.** The settings list each
  start battery with the engine it starts, picked from the names the server already
  has. Several of each are allowed, whatever they are called: `port` and
  `starboard`, or `0` and `1`. One battery may start two engines.
- **Both follow common use.** `starter` is the [specification's own example][s-ex], and
  a [published plugin][p-bves] has `starter` and `main` as its defaults. This boat uses
  both.
- **Treat them as permanent once readings are stored.** History, dashboards and
  displays look a reading up by its path. After a rename, old readings stay under
  the old name.

[s-bat]: https://github.com/SignalK/specification/blob/v1.8.6/schemas/groups/electrical.json#L341-L348
[s-eng]: https://github.com/SignalK/specification/blob/v1.8.6/schemas/groups/propulsion.json#L6-L9
[s-ex]: https://github.com/SignalK/specification/blob/v1.8.6/mdbook/src/data_model_multiple_values.md?plain=1#L17-L18
[p-bves]: https://unpkg.com/signalk-battery-voltage-engine-state@1.0.0/index.js

## New paths

A new path is one we name ourselves, because the schema has none. Each is on by
default, and its name is a setting: clear it and that path is off. The full list,
with what is lost by turning each off, is in [plugin.md](plugin.md#what-it-publishes).

One of them the HALMET would write. **Proposed, not agreed:**

| Path | Unit | Why |
|---|---|---|
| `electrical.batteries.starter.cranking.lowestVoltage` | V | the lowest point of the dip lasts a few milliseconds. The 2 ms samples now show it, so this path may not be needed |
| `electrical.batteries.starter.cranking.peakCurrent` | A | the amps at that same moment |

## Timing

- **Idle:** voltage and current at the ordinary slow rate.
- **Rolling window:** voltage and current are sampled as a pair every 2 ms, and
  sampling never stops. So the span below can start before the attempt is detected
  and include the inrush.
- **During an attempt:** every 2 ms pair is sent from 50 ms before to 250 ms after the
  inrush, and the same around the release (*guess*). In between, each value is the mean
  over 20 ms. Voltage and current cover the same window, with one timestamp, in one
  delta. Why these speeds: [plugin.md](plugin.md#what-is-measured).
- **Not yet shown on the HALMET:** [halmet.md](halmet.md) is still designed for 100 ms.
  Its screen shares the sensor's data wires and can hold up a reading by about 3 ms.
- **An attempt begins** when the voltage is 0.5 V below its mean over the second
  before (*guess*), or, with a shunt, when discharge passes 100 A (*guess*).
- **It ends** when, for 2 s, the voltage has been less than 0.5 V below its starting
  level and discharge has been under 100 A, or after 30 s (*guesses*). **Proposed:**
  the earlier rule, "above halfway between lowest and starting level", can be true
  while the engine is still cranking. [halmet.md](halmet.md) still has it.
- **Span:** from at least 1 s before it begins until it ends. A failed attempt is
  sent the same way.
- **One definition.** Both halves use these limits, and a change is made in both.
- **Timestamp:** when the sample was taken. Samples may arrive late, in order.
- **Missing is missing.** A value that was not measured is not sent: no zero, no
  estimate.

## Example: one window while cranking

```json
{"updates": [{"timestamp": "2027-01-04T17:20:32.400Z", "values": [
  {"path": "electrical.batteries.starter.voltage", "value": 11.5},
  {"path": "electrical.batteries.starter.current", "value": -200}
]}]}
```
