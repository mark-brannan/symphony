# Dry bilge: when the pump runs

The dry-bilge pump (P3, a small diaphragm pump with a sponge pickup) needs
something to tell it when to run. A float switch is out: the water in question
is below the level a float would catch.

## Decision

2026-12-30: a timer and a two-contact probe, both on the
[midship ESP32](../../diagrams/electrical/midship-board.md). The probe is built
from leftover 1/2 in PEX and titanium rod. The rods are titanium only. The build
may change once work starts.

Nothing here has been built or tested; the [bench test](bench-test.md) comes
first. Voltages are calculated. Times and thresholds are guesses to tune.

## How it runs

| What happens | The pump |
|---|---|
| Probe reads wet for 5 minutes | runs |
| Once a day, whatever the probe says | runs for 20 seconds, and keeps going if its current says it is moving water |
| Pump current drops to its dry level | stops |
| 5 minutes of running | stops, always |
| Just stopped | waits 30 minutes before the probe can start it again |

The timer and the probe check each other, so a failure in either one shows:

| Seen | Means | The board |
|---|---|---|
| Probe reads 3.3 V | cable or crimp broken | raises an alarm; the daily run carries on |
| Daily run finds water, probe says dry | probe fouled or set too high | raises an alarm |
| Probe says wet, pump current says dry, twice running | film of salt or grime across the tips | raises an alarm and ignores the probe until it next reads dry; the daily run carries on |

**Measure the pump's current before connecting the probe.** The firmware leaves
current sensing off until its wet and dry levels are known. Until then:

- of those three alarms, only the broken-cable one works;
- the daily run is always 20 seconds, even if there is water;
- grime across the tips would run the pump dry for 5 minutes in every 35, with
  no alarm.

To measure it, use a multimeter on its 10 A range: pump in a bucket, pump on a
damp sponge, then a few seconds dry. If wet and dry look alike, the limits above
stay, and the probe needs a longer rest between runs.

## The probe

![Cutaway](probe-cutaway.svg)

### Parts

| Part | Amount | Cost |
|---|---|---|
| 1/2 in PEX | about 300 mm (12 in) | on hand |
| Titanium TIG rod, grade 2, 1/16 in | 200 mm (8 in) | [$5 a rod](https://hammerconceptsanddesigns.com/products/titanium-tig-filler-rods-gr2) |
| 18 AWG 2-conductor tinned cable, jacketed | probe to board, plus 300 mm | not priced |
| Uninsulated butt connectors, 16-14 AWG | 2 | not priced |
| 470 kΩ resistor, 1/4 W, with leads | 1 | not priced |
| Epoxy, slow-setting and thin enough to inject | about 15 mL | not priced |
| Syringe, 10 mL, blunt tip that fits a 3/16 in hole | 1 | not priced |
| At the board: 10 kΩ × 3, 220 kΩ × 1, 10 nF × 1, 10 µF 50 V ceramic × 2 | | not priced |

Tools: drill with 3/16 in and 5/64 in bits, crimper, hacksaw, sandpaper,
multimeter, packing tape, modelling clay, a scrap block of wood at least
35 mm thick.

### Build

![Six steps](probe-build-steps.svg)

It splits into two short sessions, with the epoxy hardening in between.

**Session one: up to the epoxy**

1. **Drill the PEX.** Cut about 300 mm. Drill straight through both walls 8 mm
   from one end, and again 72 mm from that end. Roughen the inside of that end
   with sandpaper.
2. **Cut the rods.** Two pieces: 52 mm (A) and 71 mm (B). Sand them
   bright all over.
3. **Strip the cable.** Take off 50 mm of jacket. Trim wire A to 42 mm and wire
   B to 23 mm, and bare the last 7 mm of each.
4. **Crimp.** In each connector: rod in one end; wire and one resistor leg in
   the other. The resistor sits between the wires, above connector B. Slide
   thin tubing or tape over the long resistor leg. Tug every joint hard.
5. **Check.** The rod tips should end level. The multimeter across the two rods
   should read about 470 kΩ. If it reads open or near zero, redo a crimp now; after
   the epoxy it is too late.
6. **Make the block.** Drill two 5/64 in holes in the scrap wood, 7 mm apart and
   30 mm deep. Cover the top with packing tape, pierce it, and stand the rods in
   the holes, right to the bottom. The block sets the spacing and keeps epoxy
   off the tips.
7. **Slide the PEX down** over the cable until it stands on the tape. Press clay
   round its foot so it cannot leak.
8. **Inject the epoxy** through one lower hole, with the other taped. Go slowly
   until it oozes from the upper holes. Tape the lower hole as the syringe comes
   out. Leave it upright until it is hard.

**Session two: finish and test**

9. **Coat the rods.** Lift it off the block and turn it tips up. Wrap the last
   6 mm of each rod in tape, brush epoxy on the rest, and peel the tape before
   it sets.
10. **Test it dry.** Across the two wires at the board end: about 470 kΩ.
11. **Test it wet.** Stand the tips in a cup of water with a teaspoon of salt.
    The reading should fall below 50 kΩ. It will wander; that is normal. Dry
    the tips and it should climb back to about 470 kΩ.

### Why PEX needs the holes

Epoxy cannot be relied on to stick to PEX. The hardened plugs in the four holes
hold the core in place instead. If water creeps between the epoxy and the pipe
it reaches nothing, because the rods, crimps and wires are inside the epoxy.

### Using thicker rod

| Titanium rod | What changes |
|---|---|
| 3/32 in | 12-10 AWG butt connectors, 7/64 in holes in the block |
| 1/8 in or thicker | too tight for two crimps in 1/2 in PEX; go up to 3/4 in PEX, and dry-fit first |

Both rods must be titanium. Stainless can corrode where it enters the epoxy, and
two different metals in salt water make a small battery, which corrodes one of
them.

## Fitting it

![Installed](probe-install.svg)

1. Find the lowest point where water collects. Put the probe 50 to 100 mm from
   the sponge. A damp sponge touching the tips would read wet all the time.
2. Stand the tips on two stacked quarters, tie the PEX to something fixed with
   two cable ties, and take the quarters away.
3. Run the cable to the board with no splices in the bilge, and into the
   enclosure through a cable gland.

To clean it, wipe the tips and rinse with fresh water. To replace it, undo two
terminals at the board.

## At the board

The probe shares a sealed enclosure (IP6x) with switched 12 V circuits, and
those come first when the terminals are laid out. The enclosure keeps the
terminals dry; nothing here relies on a drip loop.

If salt damp does get in, a film from a 12 V terminal to a probe terminal
corrodes the 12 V one. The capacitors cannot stop that, and the readings may not
show it. Looking does: whenever the probe is cleaned, open the enclosure and
check for damp, and for green or white deposits on the terminals.

## Wiring

![Wiring](probe-wiring.svg)

- **Pins:** GPIO 16 and 34 are free in the
  [pin map](../../diagrams/electrical/midship-board.md#pin-map). They become
  final when the firmware takes them. GPIO 16 is free only on ESP32 modules
  without PSRAM.
- **Each reading:** every 10 seconds, GPIO 16 goes high for 10 ms, and the board
  reads GPIO 34 at the end of it. Then GPIO 16 goes low and stays low until the
  next reading.
- **Corrosion:** C2 and C3 block any steady current through the probe, whether
  from a pin stuck high or from stray 12 V in the bilge. What each reading sends
  out, at most 15 µA for 10 ms, comes back when GPIO 16 goes low.
- **Grounded water:** bilge water may touch metal tied to battery negative. The
  probe still reads wet, because water pulls GPIO 34 down either way.
- **Faults:** if a probe wire ever touches 12 V, a pulse under 1 mA reaches the
  ESP32, then C2 and C3 block the rest. A capacitor that fails open reads as a
  broken cable. One that fails shorted does not show.

| Across the tips | GPIO 34 reads |
|---|---|
| cable broken | 3.3 V |
| nothing | 2.3 V |
| 127 kΩ, the "wet" line | 1.2 V |
| 20 kΩ | 0.5 V |
| 2 kΩ | 0.3 V |
| water grounded to battery negative | about 0.2 V |

The "wet" line is a setting. Set it from readings taken in the bilge: tips
wiped dry, tips just out of the water, tips in it.

## Drawings

`python3 research/dry-bilge/probe-diagrams.py` regenerates all four.
