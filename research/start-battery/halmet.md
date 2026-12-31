# Start battery: the HALMET half

How the HALMET measures each engine start and sends it to Signal K. A design:
nothing here is built or measured on the boat. Solace has a shunt; its rating
isn't recorded yet, and where it goes and how it reaches the HALMET are open. The plugin that judges
the numbers is a separate document.

**The contract can be met.** It takes a shunt with an INA228 chip in a small
isolated box at the start battery, one new task in the firmware, and a small
patch to SensESP, the library the firmware is built on.

Figures are marked **D** (datasheet or source code, linked), **C** (calculated
from those) or **G** (guess). None is measured.

## What one start looks like on the wire

Each 100 ms window is one Signal K update: both values, one timestamp.

```json
{"updates": [{
  "timestamp": "2027-04-02T16:20:03.400Z",
  "source": {"label": "symphony-halmet"},
  "values": [
    {"path": "electrical.batteries.starter.voltage", "value": 11.21},
    {"path": "electrical.batteries.starter.current", "value": -312.4}
  ]}]}
```

## Wiring

```mermaid
flowchart LR
  subgraph BAT[Start battery]
    P[+ post]
    N[− post]
  end
  P -->|starter cable| ENG[Starter and engine block]
  ENG -->|all negatives| S[Shunt 500 A / 50 mV]
  S --> N
  subgraph POD[Isolated box at the battery]
    INA[INA228]
    ISO[I2C isolator]
    REG[3.3 V regulator]
  end
  P -.->|fused: bus voltage and supply| POD
  S -.->|two sense wires, each fused at the shunt| INA
  N -.->|chip ground| INA
  INA --- ISO
  ISO -.->|SDA, SCL, 3.3 V, ground| H[HALMET J702]
```

## 1. Sampling

**Pick: a separate FreeRTOS task owns the ADS1115 and the INA228. The event loop
never reads either.**

The event loop can't hold a 100 ms window today:

| What blocks the loop now | How long |
|---|---|
| Four ADC channels, back to back, every 500 ms, at the library's default 128 samples/s ([source][ads-lib]) | about 40 ms (C) |
| Five OLED rows a second; each `PrintRow` resends the whole screen at 400 kHz | about 115 ms (C) |

Both already interrupt the 10 ms flame sampling.

| | With the shunt | A1 only, before the shunt |
|---|---|---|
| Chip setting | INA228: 1,052 µs per conversion, bus and shunt in turn, average of 4 | ADS1115: 250 samples/s, continuous on A1 |
| Readings per 100 ms | about 11 pairs (C) | about 20 (C) |
| Other channels | A1–A4 at the slow rate | A2, A3, A4 take turns, one reading per window |

- The INA228 has one converter and [alternates between bus and shunt][ina228].
  Averaging interleaves them, so voltage and current cover the same window.
- The ADS1115 [settles in one conversion][ads1115] after a channel change, and its
  rate varies ±10 % (D).
- The Wire library locks the bus per transfer. The task waits for at most one
  128-byte piece of an OLED redraw, about 3 ms (C).
- The A1-only plan uses about 13 % of the I2C bus at 100 kHz (C).
- Separate improvement: redraw the OLED once a second, not five times. That cuts
  its stall to about 23 ms (C).

## 2. Detecting an attempt, and keeping the second before it

The task always computes 100 ms means into a ring buffer, so the second before
is already there when the trigger fires.

| | Rule | Status |
|---|---|---|
| Start, with shunt | current below −100 A | G; above glow plugs, below cranking |
| Start, A1 only | voltage 0.5 V under the mean of the last second | G |
| Before | the 15 windows before the trigger (1.5 s) | |
| End | voltage back over halfway between its low and its starting level, for 2 s | G |
| Cap | 30 s, then a new burst | G |

Success plays no part in the trigger, so failed attempts are recorded too. A
second try inside the 2 s joins the same burst. A false trigger costs a few
seconds of extra data. All the thresholds are web-UI settings; the first real
starts set them.

## 3. Two values, one delta, a chosen timestamp

**Not with SensESP's normal outputs. Yes with a delta we build ourselves.**
Read in SensESP 3.6.0; the delta queue is the same in 3.5.0.

- [`SKDeltaQueue`][queue] merges everything waiting into one update and writes no
  `timestamp`. The server then stamps the time of arrival.
- [`SKWSClient::sendTXT()`][ws] is public and sends any text, so it can carry
  the JSON above. It has two faults for this use: it can block the event loop for
  5 s, and it doesn't say whether the send worked.
- **Pick:** a small SensESP patch, a send that doesn't wait and returns success or
  failure. The library already sends its own deltas that way.
- SensESP drops its own deltas over 1,024 bytes, because a longer one can break
  the connection. Ours stay under that: four windows per message.
- The server keeps a timestamp it is given, unless `overrideTimestampWithNow` is
  on. This repo's settings don't turn it on.

**Time.** SensESP has no clock and the firmware sets none. The design:

1. Every sample is stamped with the ESP32's own microsecond counter.
2. The HALMET asks the Signal K host for the time by NTP. The boat Pi's
   [chrony drop-in](../../ansible/roles/clock/files/symphony.conf) already allows
   that from the boat network, and it is the clock the server itself uses.
3. Counter values become real times when a burst is sent. A start before the first
   sync is held, then sent with correct times.
4. If the server is connected but no time arrives for 10 minutes, the burst is
   dropped and logged. It is never sent with a guessed time.

All four contract paths go through this one sender, so an ordinary reading can't
overtake a held burst.

## 4. WiFi or the server down during a start

**The burst is held in RAM and sent later, in order.**

| | |
|---|---|
| Per window | 6 bytes: voltage, current, revolutions |
| Room for | 600 windows, 60 s of bursts: several starts |
| RAM | 3.6 KB buffer, about 3 KB task stack (G), 1 KB message |
| Catching up | four windows every 100 ms; a 30 s burst takes about 8 s (C) |

An attempt is lost, in whole or part, when:

- the HALMET loses power or restarts before sending;
- the buffer fills: the oldest whole attempt goes first;
- the link dies silently: windows sent before the HALMET notices are gone, because
  the contract has no acknowledgement.

Flash would survive a power cut, but starts at sea with the server down and then a
HALMET restart should be rare enough to leave it out (G). Before merging any of this, compare
"Largest free block" on the status page with and without it: the TLS connection
needs that memory, and no baseline is on record.

## 5. The shunt

**Proposal: INA228, isolated, on Solace's shunt if its rating fits.** The figures
below assume 500 A / 50 mV until the label is read.

| Stamped on the shunt | INA228 reads up to (C) | Fits? |
|---|---|---|
| 500 A / 50 mV | 1,638 A | yes |
| 500 A / 75 mV | 1,092 A | yes |
| 300 A / 75 mV | 655 A | only if the peak stays under that; unknown |
| 200 A / 75 mV | 437 A | no: the peak would likely clip (G) |

To check the label: pass a steady 5 A or more, metered, and read the millivolts
between the two small sense screws. 5 A through 500 A / 50 mV gives 0.5 mV (C).

**Size.** Sellers list the 3QM30 starter at [1.8 kW][starter-18] or
[1.4 kW][starter-14]; no Yanmar document with a cranking current turned up. Expect
200–350 A turning and a brief peak of 500 A or more (G). The starter's own label
would settle which one is fitted. At 300 A the shunt drops 30 mV and makes 9 W for
a few seconds (C). The INA228's ±163.84 mV range reads this shunt up to 1,638 A (C),
so the peak won't clip.

**Chip.** State of charge decides it:

| | INA228 | INA226 |
|---|---|---|
| Range | [±163.84 mV][ina228] | [±81.92 mV][ina226] |
| Peak it can read on this shunt | 1,638 A (C) | 819 A (C) |
| Worst zero error | [1 µV][ina228p] = 10 mA (C) | [10 µV][ina226] = 100 mA (C) |
| Drift from that, of 70 Ah | 0.24 Ah a day, 0.3 % (C) | 2.4 Ah a day, 3.4 % (C) |
| Counts charge by itself | yes | no |

**Isolation is required, not a refinement.** J702 is on the HALMET's
unisolated side: in [Hat Labs' board file][pcb] its pin 1 is `GND`, the same net as
the 12 V input, while every A and D input is on the isolated `GND1`. That makes its
ground the house supply's. A plain ground
wire from there to the start battery would sit in parallel with the cranking
cable and carry part of its current. The isolator breaks that path. No ready-made
isolated INA228 board turned up, so this is likely a small workshop board.

**Conductors.** How they leave the enclosure is decided separately.

| From the HALMET (J702) to the isolated box | |
|---|---|
| SDA, SCL | data and clock |
| 3.3 V | powers the isolator's HALMET side only, a few milliamps (G) |
| Ground | the HALMET's, ending at the isolator |

| Local, at the battery | |
|---|---|
| Battery + | bus voltage and the box's own supply, fused |
| Battery − | chip ground |
| Two sense wires | one from each side of the shunt, fused |

Other voltage and current chips outside the enclosure can share the same four
HALMET conductors, each at its own address. The INA228 has
[16 addresses][ina228p]; 0x4b is taken by the onboard ADS1115. Each chip on a
different battery or ground needs its own isolator.

Keep the run under about 2 m (G). The OLED code switches the bus to 400 kHz, so
the cable has to work at that speed. The real distance is unknown.

**Fuses.** 0.5 A at the shunt end of each sense wire, as on the
[midship board](../../diagrams/electrical/midship-board.md#why-the-shunts-are-in-the-negative-lead),
and 0.5 A at the positive post. The chip's ground wire goes to the battery post
unfused. All are crimped ring terminals.

**The negative wiring.** The battery's negative post carries the shunt and the
chip's ground wire, and nothing else. The engine block, the IP22 charger, any
battery isolator or DC-DC charger, and any bond to the house negative all move to
the other side of the shunt. Whatever stays on the post is invisible to the count.

**Which voltage to publish: the chip's, not A1's.**

| | INA228 bus voltage | A1 |
|---|---|---|
| Measured from | the battery's own two posts | the input's ground wire |
| Same window as current | yes, in the chip | only by software alignment |
| Resolution | [0.195 mV][ina228] | 1.25 mV (C) |

A1 shares its ground, `GND1`, with [D1–D4][pcb], and the
[enclosure plan][box] ties that ground to the engine block. So A1 leaves the drop
in the negative cable inside the reading: at 300 A through 1 mΩ (G), 0.3 V (C).
Running A1's ground to the battery post as well would put a signal wire in
parallel with the cranking cable. Don't. A1 serves until the shunt is fitted,
then stays as a cross-check that isn't published.

## 6. Does the HALMET stay up?

**Probably yes; it isn't wired yet.** The plan feeds it from the house wiring, and
the house bank is separate and lithium, so the start battery's dip shouldn't reach
it. Even on the start battery it would have room: the board accepts
[5–32 V][halmet-hw], and a healthy crank stays above about 8 V (G).

Two checks aboard: which battery that house feed really comes from, and whether a
battery isolator (VSR) joins the banks while cranking. If it does, the house bank carries part of
the start. Resistance still comes out right, since voltage and current are both
taken at this battery, but the current looks low. The status page shows "brownout"
if the HALMET ever restarts during a crank.

The isolated box runs from the start battery through its own regulator.

## 7. Revolutions: cranking or running

| | Expected | Status |
|---|---|---|
| Cranking | 3–5 Hz (200–300 rpm) | G |
| Idling | about 13 Hz (800 rpm) | G |
| Dividing line | 8 Hz, held for 2 s after the voltage recovers | G |

**A reading of 0 while cranking doesn't mean the engine isn't turning.** If the
flywheel sender is a magnetic pickup, its signal shrinks with speed and may stay
under the input's 1.5 V threshold until the engine fires. So the plugin can trust
"above 8 Hz means running" and must not read anything into 0.

The number is also wrong until calibrated: the firmware assumes 100 pulses per
turn. Settled by putting a scope on the sender while cranking, then counting its
pulses per turn. Revolutions update every 500 ms and carry their own timestamp.

## 8. Bench test

A known resistor plays the battery's internal resistance. If the published pairs
give that resistor back, the pairing is right.

```text
12 V supply ──[ 0.22 Ω, 25 W ]──┬── "battery +" ──[ switch ]── 55 W bulb ──┐
                                └── INA228 bus voltage                      │
12 V supply − ── "battery −" ──────────────[ shunt ]────────────────────────┘
```

The bulb draws about 4.5 A, so the voltage falls about 1 V (C). Set the trigger to
−2 A for the test.

| Do | Pass |
|---|---|
| Switch on for 3 s | voltage drop ÷ current = the resistor as metered, ±5 % |
| Read the received deltas | 10 a second, both values in each, 1 s before, 2 s after |
| Do it with D1 on the 380 Hz test pin, then unplugged | the same burst both times: success plays no part |
| Stop the server, switch on twice, start the server | both bursts arrive, in order, with the true times |
| Restart the HALMET with NTP blocked, switch on, unblock | held, then sent with the true time |
| Pulse the flame input for 20 ms, 50 times, during bursts | all 50 seen |
| Unplug the isolated box | voltage and current both stop; neither reads 0 |
| Leave it connected overnight | "Largest free block" steady, no reconnects |

The bench can't show the real peak current, electrical noise from the starter, or
the flywheel sender's signal. The first starts aboard do.

## Proposed edits to `reference/halmet_firmware.md`

- *In the firmware today*, A1: "ground is shared with the engine block, so
  cranking readings include the negative cable's drop."
- *Planned › Electrical*: add start-battery current, INA228 and shunt in an
  isolated box, on `electrical.batteries.starter.current`.
- *Integration points* and *Open*: both read as if external I2C were isolated. It
  isn't: the onboard ADS1115 is, J702 is not. Anything wired from J702 to another
  battery needs its own isolator.

## Your call: 2

1. **Put the shunt on the start battery's negative, with its chip in an isolated
   box beside it?** Pick: yes, once its label is read.
   - It gives both resistance and state of charge; a clamp's zero drifts too much to count charge.
   - Every other negative on that battery post has to move to its far side.
3. **Offer the send change to SensESP publicly?** Pick: yes, and carry it as a
   local patch until they take it.
   - It is a public post in the project's name.

[ads-lib]: https://github.com/adafruit/Adafruit_ADS1X15/blob/master/Adafruit_ADS1X15.cpp
[ads1115]: https://www.ti.com/lit/ds/symlink/ads1115.pdf
[ina228]: https://www.ti.com/lit/ds/symlink/ina228.pdf
[ina228p]: https://www.ti.com/product/INA228
[ina226]: https://www.ti.com/lit/ds/symlink/ina226.pdf
[queue]: https://github.com/SignalK/SensESP/blob/v3.6.0/src/sensesp/signalk/signalk_delta_queue.cpp
[ws]: https://github.com/SignalK/SensESP/blob/v3.6.0/src/sensesp/signalk/signalk_ws_client.cpp
[halmet-hw]: https://docs.hatlabs.fi/halmet/hardware/
[pcb]: https://github.com/hatlabs/HALMET-hardware/blob/e8bffda7a83aede84c1d496083c84866a5130c25/HALMET.kicad_pcb
[box]: https://github.com/mark-brannan/workshop/tree/main/projects/halmet-enclosure-mount#external-wires-and-glands
[starter-18]: https://www.marineparts.fi/en/p/starter-motor-for-yanmar-3hm-3qm30-4jh-diesel-engines-710011
[starter-14]: https://www.parts4engines.com/yanmar-2qm-3qm-starter-motor/
