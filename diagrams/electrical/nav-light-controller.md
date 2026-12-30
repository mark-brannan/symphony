# 12 V navigation-light controller — ESP32 + optocouplers, with a manual fuse bypass

Seven 12 V lighting channels switched by an ESP32 through optocouplers, each
one paralleled by a blade-fuse slot that turns the light on unconditionally
when a fuse is inserted. The electronics are the convenience; the fuse block
is what gets the boat legally lit when they fail.

**Scope of this document:** from the +12 V main run arriving at the board, to
the terminals where each fixture's pair lands. Nothing upstream of that feed —
its breaker, its switch and its own protection are treated as existing and
correct — and nothing inside the fixtures.

**Not settled here:** conductor gauge, fuse values and MOSFET part numbers.
Loads are unmeasured. Every number below marked *stand-in* is a working
placeholder chosen to make the topology concrete, not a specification.

## Diagrams

| | |
|---|---|
| [System block](nav-light-block.svg) | seven channels, both fuse blocks, one ESP32 |
| [One channel in detail](nav-light-channel.svg) | gate network, optocoupler, both current paths |
| [Feedback options](nav-light-feedback.svg) | what the ESP32 can know about a channel |

Regenerate all three from the repo root:

```bash
python3 diagrams/electrical/nav-light-diagrams.py
```

## Channels

| | Channel | Fixture | Run, one-way (*stand-in*) |
|---|---|---|---|
| CH1 | Masthead, leg 1 | mode-select leg of the masthead unit | 18 m |
| CH2 | Masthead, leg 2 | mode-select leg of the masthead unit | 18 m |
| CH3 | Masthead, leg 3 | mode-select leg of the masthead unit | 18 m |
| CH4 | Sidelights | port + starboard, one channel | 6 m |
| CH5 | Stern light | white 135° | 7 m |
| CH6 | Steaming light | forward-facing white 225° | 14 m |
| CH7 | Spreader lights | deck work light — not a navigation light | 10 m |

Run lengths are derived from the vessel's own particulars — 37' 11" LOA, mast
54.5 ft above DWL (`reference/specs.md`) — plus routing allowance. They are
here so the topology has something to hang on, not because anything has been
measured.

Port and starboard sidelights share one channel deliberately: they are never
shown independently, so splitting them would double the parts for no operating
case. If they are separate fixtures with separate runs, they still branch after
CH4's branch fuse.

### The masthead is three channels, not one

**The board does not know what any channel is connected to.** All seven are the
same circuit; the names in the table are labels on a terminal strip and rows in
a firmware table, not design decisions.

That matters most at the masthead. The fixture up there is a combination unit
whose mode is selected by *which powered leg is energised* against a shared
negative — all-round white, coloured, and a flashing mode, in some
combination. Exactly which is not established, and it may be replaced. So the
masthead is modelled as **three identical channels feeding one fixture**, and
nothing in the wiring depends on knowing what each leg does:

- Each leg is one high-side switch, the same as every other channel.
- Any leg that turns out not to exist is simply an unused channel. A leg
  costs one MOSFET, one optocoupler, four resistors and two fuse positions.
- A tricolour, a red-over-green pair and a plain anchor light are all *one leg
  each* — a red-over-green pair is specified by COLREGS Rule 25(c) as a
  vertical pair always shown together, never one without the other, so it wires
  like the two sidelights do: both lamps on one leg, branching at the masthead.

**This is why the switching had to be high-side.** A mode-select fixture with a
common negative cannot be switched on its return leg at all — there is only one
return, shared by every mode. Switching the positive leg of each mode is the
only topology that works, which the design already does for unrelated reasons.

**Cable to the masthead:** one conductor per leg plus the common negative, so
four conductors for a three-mode unit, split at the masthead. One run, not
three.

### The masthead legs must be mutually exclusive — and the bypass can defeat that

Energising two legs of a mode-select fixture at once is at best undefined and
may back-feed through the fixture's internal wiring. Firmware must treat CH1–CH3
as a radio group: exactly one on, or none.

The bypass block can break that rule, and this is the one place where the
bypass's unconditional nature bites. Two bypass fuses fitted in the masthead
group energise two legs simultaneously with nothing to stop them. Mitigations,
in the order they are worth doing:

1. Group the three masthead positions together in the bypass block, at one end,
   with a single label: **one at a time**.
2. Keep only one spare fuse for the masthead group in the boat's spares kit, so
   the obvious action is the correct one.

No hardware interlock. An interlock would have to be defeatable by the bypass
fuse to be safe in the case the bypass exists for, and something defeatable is
not an interlock. Confirming what the fixture actually does when two legs are
hot is worth doing on the bench before this ever matters at sea.

### Spreader lights are the biggest load on the board

CH7 is not a navigation light and has no COLREGS mode. It is on the board
because it is a switched 12 V circuit that wants remote control, and because
the channel was already there.

Size Q7 for it separately: a pair of spreader floods can draw several times any
single nav light, which makes CH7 — not the masthead — the channel that sets
the board's worst-case dissipation and its share of the main run.

**Stern is on the board.** Its wire run goes to the transom rather than the
mast, which is a wiring question, not a switching one. Keeping it here means
one bypass block, one ESP32, one failure surface, and the same failover story
for every light that COLREGS requires underway.

## How one channel switches

The ESP32 does not switch anything. It lights an LED inside an optocoupler;
the optocoupler's phototransistor pulls the gate of a P-channel MOSFET down
from the +12 V rail; the MOSFET connects the rail to the fixture.

The signal chain, with *stand-in* values:

| | | |
|---|---|---|
| R3 | 220 Ω | ESP32 GPIO to opto LED. (3.3 − 1.2 V) / 220 Ω = **9.5 mA** |
| R4 | 10 kΩ | GPIO pulldown |
| U1 | PC817 | or any transistor-output optocoupler |
| R1 | 100 kΩ | gate to source — holds Q1 **off** |
| R2 | 22 kΩ | gate to the opto's collector |
| D1 | 15 V zener | V_GS clamp, gate to source |
| Q1 | P-channel MOSFET | see the spec envelope below |

R1 and R2 form a divider across the bus whenever the optocoupler conducts:

- At 12.0 V: V_gate = 12 × 22 / 122 = 2.16 V, so **V_GS = −9.8 V**.
- At 14.4 V absorption: V_GS = −11.8 V.
- At 15.0 V: V_GS = −12.3 V, comfortably inside a ±20 V gate rating and
  still below D1's 15 V, so the clamp never conducts in normal operation.

The optocoupler has to sink only 12 V / 122 kΩ ≈ **98 µA**. A PC817 driven at
9.5 mA can pass several milliamps even at a badly degraded current transfer
ratio, so this stage has roughly two orders of magnitude of margin and does not
care which rank of part turns up.

Turn-off is R1 charging the gate capacitance: 100 kΩ against a few nF is on the
order of a millisecond. For lamps that is irrelevant. It matters only if a
channel is ever PWM-dimmed, which would want R1 an order of magnitude smaller
and a fresh look at the whole gate network.

### Why high-side, and why a MOSFET

Switching the +12 V leg rather than the negative leg leaves every fixture's
negative permanently bonded to the common negative bus. That matters here
because masthead fixtures often ground through mast hardware and because a
low-side switch leaves the fixture's negative sitting at +12 V, through the
lamp, whenever the light is off — an invitation to galvanic mischief and to
confusing meter readings.

A MOSFET over a relay: no coil current for the hours these lights are on, no
contacts to film over in salt air, no click, and nothing mechanical at the top
of a list whose entire purpose is not failing. The cost is that a MOSFET fails
in whichever state it fails in, including shorted-on. That is the argument for
the branch fuse being a real fuse rather than the MOSFET's own protection.

### MOSFET spec envelope

Not a part number — the envelope any candidate has to clear:

| | |
|---|---|
| V_DS | ≥ 40 V; 60 V preferred, for alternator load-dump headroom |
| V_GS | ±20 V minimum |
| I_D continuous | ≥ 4× the channel's steady draw, at the case's real temperature |
| R_DS(on) | low enough that I²R at maximum load stays a small fraction of a watt |
| Inrush | only if a filament is still fitted: must sit inside the SOA curve for the cold-filament surge |

## LED is the design case

The fixtures will be LED (owner's decision, 2026-09-26): whatever filaments
remain today are being replaced, and may be gone before this board is ever
installed. **Nothing in the topology depends on it.** What it decides is the
deferred numbers — gauge, fuse ratings, the MOSFET part — and one check on the
feedback option.

Working *stand-in*: an LED nav light draws **0.2–0.5 A** at 12 V; a pair of
LED spreader floods **2–3 A**, which is why CH7 sizes the board. Do the
ampacity work against these, plus whatever margin the run's voltage drop
wants; a regulated LED driver is flat down to its dropout, so the run is
forgiving of drop until it suddenly isn't.

**Option B needs checking against the actual fixtures.** A filament pulls the
sense node firmly to zero when the channel is off. Some LED fixtures present a
high-impedance input in standby, and then the only things on that node are
Q1's off-state leakage and the sense divider's own 122 kΩ to ground: a few
microamps of leakage is enough to lift it into a false "energised." Measure the
off-state reading with the real fixtures before trusting option B, and if it
floats, a lower-value divider or a small bleed resistor at the fixture end
fixes it.

### If a filament is still fitted at install

A tungsten lamp changes two things, both temporary. Its steady draw is
5–10× an LED's (a 25 W fixture is **2.1 A**), and its cold resistance is a
tenth or so of its hot resistance, so it draws **20–30 A** for the first few
milliseconds. Consequences, for as long as any channel still has one:

- *Conductor and branch fuse* on that channel are sized to the filament's
  steady current. ATC/ATO blade fuses have enough I²t to ride the surge at any
  sane rating; no slow-blow part is needed.
- *MOSFET SOA.* Q1 spends its turn-on transition in the linear region carrying
  the surge. R2 at 22 kΩ supplies roughly 8 V / 22 kΩ ≈ **360 µA** of gate
  current at the Miller plateau; against a ~40 nC gate-drain charge that is a
  **~110 µs** transition. At a mean 6 V across the device and 21 A through it,
  that is ~130 W for 110 µs — about 14 mJ, well inside a TO-220 part's 100 µs
  SOA line. Passes for any sensible candidate, but check it against the real
  part if a filament channel is ever built.
- *Stagger turn-ons* by ~100 ms in firmware so a mode change that lights three
  filaments does not put 60–90 A of combined inrush on the main run at once.
  Harmless to leave in once the filaments are gone.
- *Voltage drop.* Tungsten flux goes roughly as V³·⁴, so a 5 % drop costs about
  16 % of the light. Hold a filament channel to 3 %.

## The manual bypass

Each channel has a blade-fuse slot wired from the +12 V bus straight to the
channel's output node — the same node the MOSFET's drain lands on. Insert a
fuse and the light is on. Remove it and the ESP32 has control.

This is a hard parallel bypass with no diode and no interlock. Consequences,
all of them accepted deliberately:

- **With the fuse in, the ESP32 cannot turn that light off.** The manual path
  wins, always. That is the point: the recovery path must not depend on the
  thing it is recovering from.
- Both paths can conduct at once. They join the same two nodes, so this is
  harmless.
- No back-feed problem. Q1's body diode runs drain-to-source; with the output
  node held at bus voltage by the fuse, it is not forward-biased.
- **A fuse left in is invisible.** The light behaves correctly — it is on —
  and stays on when the ESP32 says off. Nothing in the v1 build detects this.
  See the feedback options.

The bypass block is a separate fuse block from the branch fuses, and it is
**normally empty**. An empty block is a much stronger visual signal than a
labelled position in a shared block, and it makes "is anything bypassed?" a
question answered by looking rather than by tracing.

### Do not use a fuse block with blown-fuse indicator LEDs

For the bypass block specifically. Those indicator LEDs sit in parallel with
each fuse position and light when the fuse is open — which, in this block, is
the normal state of every position. Each one would then trickle its indicator
current through the fixture to ground: enough to make a modern LED nav light
glow faintly, permanently, and enough to make the block look like a full set of
blown fuses all the time. Use a plain block.

## Fusing

The main run into the board is protected at its source, per the scope above.
Two things are added here.

| | |
|---|---|
| **F-LOGIC**, 1 A (*stand-in*) | the tap feeding the ESP32's buck converter |
| **F1–F7**, per channel (*stand-in*) | branch protection, sized to each run's conductor |

The branch fuses sit **downstream of where the MOSFET and the bypass fuse
join**, so one fuse protects the run to the fixture no matter which path is
energising it. This is why there are two blocks rather than one: it is
tempting to let the bypass fuse do double duty as branch protection, but then
the electronic path — the one used every day — has no protection nearer than
the panel, and a short in the masthead wiring takes out the whole board.

The bypass fuse's own rating should match its branch fuse; there is no case
where you want the bypass path to carry more.

## What happens when things fail

| Condition | Result |
|---|---|
| ESP32 unpowered | All channels off. R1 holds every gate at its source. |
| ESP32 booting, GPIO high-impedance | All channels off. R4 holds each opto LED dark until firmware drives the pin. |
| ESP32 hung with outputs latched | Channels stay in whatever state they were commanded. Fit the bypass fuse for anything that must be lit; there is no way to force one *off* short of pulling F-LOGIC or its branch fuse. |
| Firmware crash-loops | Channels flicker with the reset cycle. Pull F-LOGIC, fit bypass fuses. |
| Optocoupler fails open | That channel off. Bypass fuse. |
| MOSFET fails open | That channel off. Bypass fuse. |
| MOSFET fails shorted | That channel permanently **on**. Pull its branch fuse; that light is out until the board is repaired. |
| Branch fuse blows | That channel off on both paths — which is correct; the fault is in the wiring, not the switch. |

Fail-safe here means fail-**off**, and that is a real choice. The alternative —
lights that default on — is wrong for two reasons: an anchor light showing
while underway is itself a COLREGS problem, not a safe default; and a design
that defaults on gives up the ability to tell "commanded on" from "stuck on."
The bypass block is the recovery, and it is deliberately a physical act.

## Isolation: what the optocoupler actually buys

Worth being straight about. The ESP32 is powered by a non-isolated buck
converter from the same 12 V bus the lights run on, so the logic ground and the
power ground are the same net. The optocoupler is therefore **not** providing
galvanic isolation as drawn.

What it does provide, all of which is real:

- Level translation from a 3.3 V GPIO to a −10 V gate drive, with no shared
  reference between them.
- A hard barrier in the failure direction that matters: a shorted gate network
  or a punctured MOSFET puts 12 V on the phototransistor's collector, not on a
  GPIO pin.
- Immunity to ground-offset noise between the board's logic section and the
  power section, which on a boat with an alternator and a windlass is not
  theoretical.

If genuine isolation is wanted — worth it only if the ESP32 ends up powered
from somewhere other than this bus — swap the buck for an isolated DC-DC module
and keep the two grounds separate all the way to a single deliberate bond. The
rest of the circuit does not change.

## Feedback options

v1 is command-only. The board should carry the footprints for B, because the
failure this design is most likely to accumulate is a bypass fuse nobody
removed.

![Feedback options](nav-light-feedback.svg)

| | Parts per channel | Detects |
|---|---|---|
| **A — command only** *(v1)* | none | nothing |
| **B — load-present sense** | 2 resistors to an ADC | open lamp, blown branch fuse, bypass fuse left in |
| **C — current sense** | shunt + INA226 to I²C | all of B, plus partial LED-array failure and actual draw |

B is the one with the best ratio here. Two resistors reading the load side of
the branch fuse turn three currently-invisible conditions into three
distinguishable states, and one of those three — a bypass fuse still fitted —
is a condition this design creates and otherwise cannot see.

C is worth it if the channel data is going into SignalK as a real power budget
rather than as a diagnostic. That is a different reason to build it, and it can
wait until there is a reason.

## Firmware, not hardware

Which combinations are legal is a firmware question. No hardware interlock:
an interlock would have to be defeatable by the bypass fuse to be safe, and
something defeatable is not an interlock.

The modes that hold regardless of what the masthead legs turn out to be:

| Mode | Masthead | CH4 sidelights | CH5 stern | CH6 steaming | CH7 spreaders |
|---|---|---|---|---|---|
| Under power | none | on | on | on | off |
| Under sail, deck lights | none | on | on | off | off |
| At anchor | the all-round white leg | off | off | off | off |

The remaining modes need a leg identified first, and only then does the table
resolve. What the fixture's coloured mode *is* changes the row in opposite
directions, which is why none of this is in the wiring:

| If the coloured leg is | Masthead | CH4 sidelights | CH5 stern | CH6 steaming |
|---|---|---|---|---|
| a **tricolour** | that leg on | **off** | **off** | off |
| a **red-over-green** pair | that leg on | **on** | **on** | off |

A tricolour *replaces* the deck-level sidelights and stern light — COLREGS
Rule 25(b). Red-over-green is shown *in addition to* them — Rule 25(c), which
also forbids showing it together with a tricolour, so a given fixture is only
ever one of these. The sidelight and stern columns invert between the two rows,
and getting it backwards is a lights-wrong-for-the-vessel error rather than a
cosmetic one. Make it one named constant, not a condition repeated in several
places.

Combinations to refuse outright:

- **More than one masthead leg at once.** CH1–CH3 are a radio group. This is
  the hard one, because the bypass block can defeat it — see above.
- **Anchor plus any other navigation light (CH1–CH6).** At anchor is at anchor.
- **Any masthead sailing signal plus CH6.** The steaming light says
  power-driven; a tricolour or red-over-green says sailing vessel. Never both.
- **A tricolour leg plus CH4 or CH5** — but only if that leg *is* a tricolour.
  For a red-over-green leg the same combination is required rather than
  forbidden. Same inversion as the table above.

CH7 has no mode. Spreader lights are not a navigation light and should not be
tied to any of these rows; showing them underway at night ruins night vision
and can be misread from another vessel.

Under sail with a tricolour there are two legal answers — masthead or deck
level — and which to prefer is an operating choice, not a rule: the tricolour
is seen from further off and draws less, the deck-level set is better in close
quarters, where the masthead can sit above a nearby lookout's line of sight.

Two GPIO details that are hardware constraints on the firmware:

- Do not use ESP32 strapping pins for these outputs. Several are sampled at
  reset and some pulse during boot; a pin that glitches high for a few
  milliseconds flashes a nav light every time the board resets.
- R4's pulldown covers the window between power-on and the first
  `pinMode`/`digitalWrite`. Firmware should still drive all seven pins low as
  its first action.
- Space channel turn-ons by ~100 ms. Only needed while a filament is fitted,
  and harmless after.

## Bill of materials, per channel

Beyond the enclosure, terminals and the board itself:

| Qty | Part |
|---|---|
| 1 | P-channel MOSFET, per the envelope above |
| 1 | PC817 or equivalent transistor-output optocoupler |
| 1 | 100 kΩ resistor (R1) |
| 1 | 22 kΩ resistor (R2) |
| 1 | 220 Ω resistor (R3) |
| 1 | 10 kΩ resistor (R4) |
| 1 | 15 V zener (D1) |
| 1 | ATC/ATO fuse position, branch |
| 1 | ATC/ATO fuse position, bypass |
| — | *option B:* 100 kΩ + 22 kΩ to an ADC pin |

Shared across the board: the ESP32, a 12 V → 5 V buck converter, F-LOGIC and
its holder, a bus bar, and a TVS across the board's 12 V input.

## Open questions

- **What are the masthead unit's legs, and how many?** Three channels are
  allocated on the assumption of three; a fourth would need a channel and a
  conductor. This does not gate the board — spare legs cost one channel each —
  but it does gate the firmware and the mast cable.
- **Which polarity gives which masthead mode, and what gives the third?** The
  existing light stays, and the switching is designed around it (owner,
  2026-12-30). It has two terminals, one + and one −
  ([old hand notes](#old-hand-notes-on-the-mast-and-bow-lights)), and the owner
  recalls reversed polarity for some modes. So the three powered legs described
  above do not fit it: high-side switches alone cannot reverse a pair, and its
  negative cannot be shared with other lights.
- **Is "running" a tricolour?** It is on the same maker's
  [Mars-1](#what-is-published-about-the-light). Not confirmed for this light.
- **What does that fixture do if two legs are hot at once?** Worth establishing
  on the bench, because the bypass block makes it reachable by hand. If the
  answer is "damage" rather than "undefined," the labelling above stops being
  housekeeping.
- Whether the ESP32 is dedicated to this board or already carries other
  sensors, which decides whether the GPIO-strapping constraint is a free choice
  or a scheduling problem.
- **Where do the bow and spreader negatives go from terminal 5?** The old
  diagram draws no wire onward from it.

## Old hand notes on the mast and bow lights

Transcribed from the owner's old handwritten notes; not checked against the boat.

> Cables no. 2, 3, 4, 5: spreader lts. 1 & 2, bow lt. mast head nav lt.
>
> Mast head nav. lt: Combination (Strobe, Anchor, Running)

| Masthead unit | As noted |
|---|---|
| Maker | Asimow Engr. Co., Santa Monica 90404, 323-936-2444 |
| Model | Mars 3 |
| Strobe | 40–60 flashes/minute |
| Nav | 18 W |
| Bow | 10 W; may mean the separate bow light |
| Anchor | GE90 |

### The terminal strip

Six terminals, numbered from the top. The notes do not say where the strip is.
*Wire #* is the circled number the notes key as "wire #".

| Terminal | Wire # | Lands on it |
|---|---|---|
| 1 | 6, "bow lt." | bow light, white |
| 2 | 7, "mast top lt." | masthead, white and red together |
| 3 | 8 | port and starboard spreader lights, both whites |
| 4 | 12 | wire 12 on both sides, no light |
| 5 | none drawn | blacks of the bow light and both spreader lights |
| 6 | 1, "(−)" | wire 1 on both sides, no light |

Wires 6, 7 and 8 match the Bow, Anchor and Spreader breakers in
[circuit-inventory.md](circuit-inventory.md#nav-desk-terminal-strips). Wires 1
and 12 do not obviously match theirs.

### The light cables

All four are grey. The cable number is a guess from the order of the heading;
the count of ties supports it for the first three.

| Cable (*guess*) | Light | Ties | Conductors |
|---|---|---|---|
| 2 | spreader, port | 1 | white, black |
| 3 | spreader, starboard | 2 | white, black |
| 4 | bow | 3 | white, black |
| 5 | masthead | none noted | white, red, green, black |

The masthead cable's four conductors are doubled up into two:

| Masthead terminal | At the masthead | At the lower end |
|---|---|---|
| + (aft) | drawn as white and white | white and red, to terminal 2 |
| − (fwd) | green and black | green and black, each through an inline connector, then joined "to nav console"; not on the strip |

### The old switching, removed

From the owner's memory, 2026-12-30. A selector at the nav console worked an
electromagnetic relay, possibly latching, with several contacts. Small
incandescent indicator lamps sat inline with the lights. Most of this wiring has
been removed. Incandescent indicators are not wanted on the new circuits.

### What is published about the light

Searched 2026-12-30. No source found says how the modes are selected, and none
names a "Mars 3". An agent read these quotes in search excerpts; they have not
been rechecked against the pages.

| Source | What it says |
|---|---|
| [Cruising World, Oct 1991, p. 179](http://books.google.com/books?id=XbgC4rXzHVYC) | "replace your current single-function masthead light with one of our three-function lights without any additional wiring" |
| [Cruising World, Apr 1991, p. 116](http://books.google.com/books?id=jJstEru2_6IC) | "Using modern switching techniques"; "running, anchor and strobe" |
| [Henderson, *Sailing at Night*, 1987, p. 10](http://books.google.com/books?id=vG-WVXGNvnUC) | the Mars-1 "combines a tricolor navigation light, an anchor light, and a strobe flasher" |
| [Cruisers Forum thread](https://www.cruisersforum.com/forums/f14/mast-head-lights-127438.html) | a Mars-1 owner with only two wires; page not read, the site refuses automated fetches |
