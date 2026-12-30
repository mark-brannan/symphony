# Dry bilge: bench test

Three tests with the real pump, sponge and rods, before anything is glued,
crimped or printed. They answer three questions:

| Test | Question | It works if |
|---|---|---|
| 1. Pump by hand | Does the current show when the water is gone? | wet and dry readings never overlap |
| 2. Probe | Can two rods tell wet from dry, in the sponge or beside it? | wet reads under 1.2 V, and a drained sponge reads clearly higher |
| 3. Both | Does the probe start the pump and the current stop it? | five runs in a row stop on "current low" |

Do test 1 first. If the current can't show when the water is gone, the pump
needs another way to know when to stop, and test 3 waits.

The voltages and times here are calculated or guessed. The bench replaces them.

## Before you start

| Part | For test | Notes |
|---|---|---|
| Dry-bilge pump, its sponge, inlet and outlet hoses | all | same hose length and lift as on the boat |
| Tub, bucket, water from the mooring or the bilge | all | tap water can conduct better and flatter the probe |
| Bench supply, 12.9 V, limit 5 A | all | |
| 4 A fuse in a holder | all | the pump's label asks for 4 A |
| Multimeter with a 10 A range | all | |
| ESP32-WROOM-32 board, USB cable, half-size breadboard, jumpers | 2, 3 | not a WROVER: it uses GPIO 16 itself |
| Two matching metal rods, two alligator clip leads | 2, 3 | titanium if you have it; any matching pair will do |
| Resistors: 220 kΩ × 1, 10 kΩ × 3, 470 kΩ × 1 | 2 | test 3 needs one more 10 kΩ |
| Capacitors: 10 nF × 1, 10 µF ceramic × 2 | 2, 3 | no 10 µF? use a jumper in place of each, on the bench only |
| XY-MOS MOSFET module | 3 | one is on hand; solder header pins to its trigger pads |
| INA226 current sensor marked **R010** | 3 | the common R100 version stops at 0.8 A, too low for this pump |
| Schottky diode, 5 A, 40 V or more, such as SB560 | 3 | |

Keep the supply, breadboard and laptop on the far side of the tub from the
hoses, and higher than the water. Turn the supply's output off before moving
any wire.

## Test 1: pump current, by hand

![Pump, fuse and meter on the bench](bench-1-pump.svg)

1. Wire it as shown, with the supply's output off.
2. Fill the tub until the sponge sits in water. Turn the output on.
3. Once water flows steadily, write down the amps.
4. Let the tub run out. Watch the amps as the sponge drains, and note how long
   they take to settle.
5. Run each row below three times. Keep dry runs under 30 seconds.

| Condition | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| Sponge under water | | | |
| Sponge damp, tub empty | | | |
| Inlet hose in air | | | |
| Inlet pinched shut, 5 seconds | | | |
| Outlet pinched shut, 5 seconds | | | |
| Seconds from switch-on to steady flow | | | |

**Read it like this**

- **Works:** the lowest "under water" reading is above the highest "damp" and
  "in air" readings. The stop line goes halfway between.
- **Overlaps:** current can't stop the pump. Skip test 3.
- **Pinched inlet looks like "in air":** a clogged sponge will look like a dry
  bilge. The probe is then the only thing that can tell them apart.
- **Pinched outlet drops to about 0 A:** a guess: the pump has a pressure switch.

If the boat will also charge while the pump runs, repeat the first two rows at
14.2 V. If the readings shift, the stop line has to follow the voltage.

If the supply shuts off as the pump starts, raise its limit. The fuse still
protects the wiring.

## Test 2: the probe

![ESP32, breadboard and rods on the bench](bench-2-probe.svg)

### Build the breadboard

| Part | From | To |
|---|---|---|
| R1, 220 kΩ | h3 | h9 |
| R2, 10 kΩ | g9 | g15 |
| R3, 10 kΩ | d21 | d27 |
| R4, 10 kΩ, across the middle gap | f9 | c9 |
| C1, 10 nF | b9 | b12 |
| C2, 10 µF | h15 | h18 |
| C3, 10 µF | c18 | c21 |
| Black jumpers | a12 and a27 | bottom – rail |
| Yellow | GPIO 16 | j3 |
| Green | GPIO 34 | a9 |
| Black | GND | bottom – rail |
| Red clip lead | j18 | rod A |
| Black clip lead | a18 | rod B |
| R5, 470 kΩ | rod A | rod B |

Wrap each rod in tape, leaving the last 6 mm bare. That matches the planned
probe, so the numbers carry over.

### Load the sketch

Open [bench-sketch.ino](bench-sketch/bench-sketch.ino) in the Arduino IDE,
choose "ESP32 Dev Module", and upload. Set the Serial Monitor to 115200. It
prints a line every second.

**Use this sketch, not the midship firmware.** That
[firmware](https://github.com/Dark-Star-LLC/symphony-sensesp/blob/42f8f13/src/devices/midship/pumps.cpp#L227)
expects a different probe circuit, where wet reads *high*. On this one it would
take dry for wet.

### Check it, then measure

| Check, before any water | Should read |
|---|---|
| Rods in air | about 2.3 V, dry |
| One clip off | over 2.9 V, BROKEN |
| Rods touched together | about 0.3 V, wet |

If those are right, take the real readings. Wait a minute at each before writing
it down. For "just pumped", drain the sponge with the pump, wired as in test 1.

| Condition | Rods in the sponge | Rods beside it, tips on the tub floor | Beside it, tips 3 mm up |
|---|---|---|---|
| Never wetted | | | |
| Standing in water | | | |
| Just pumped | | | |
| 1 hour later | | | |
| 1 day later | | | |

A calculated guess, not measured: roughly 0.4 V in soft lake water and 0.55 V in rain.

**Read it like this**

- **"Just pumped" reads clearly higher than "standing in water":** the probe can
  tell damp from wet. Set `WET_BELOW_V` between them.
- **They read the same, but a day later reads dry:** the probe still works as a
  "maybe wet" check, with an extra short pump run or two while the sponge dries.
- **It never reads dry again:** the probe adds nothing there. Try the next column.
- **Water reads close to 1.2 V:** bare 20 mm of rod instead of 6 mm.

## Test 3: both together

![Everything connected on the bench](bench-3-both.svg)

Leave the breadboard as it is and add:

| Wire | From | To |
|---|---|---|
| R6, 10 kΩ, across the middle gap | f29 | b29 |
| Black jumper | a29 | bottom – rail |
| Black jumper | top – rail | bottom – rail |
| Orange | GPIO 19 | j29 |
| Orange | i29 | MOSFET module TRIG |
| Black | MOSFET module GND (beside TRIG) | top – rail |
| Red / black | sensor VCC / GND | 3V3 / top – rail |
| White / blue | sensor SCL / SDA | GPIO 22 / GPIO 21 |
| Thick red | supply +, fuse, sensor IN+; then sensor IN– | MOSFET module VIN+ |
| Thick black | supply – | MOSFET module VIN– |
| Thick red / black | MOSFET module OUT+ / OUT– | pump + / – |
| Diode | striped end on pump + | other end on pump – |

R6 keeps the pump off while the ESP32 starts up. A diode fitted backwards is a
short circuit and blows the fuse, so check the stripe.

1. In the sketch, set `DRY_BELOW_A` to the stop line from test 1, `WET_BELOW_V`
   from test 2, and `PRIME_S` to a little more than the slowest time to steady
   flow. Upload. The pump won't run until `DRY_BELOW_A` is set.
2. Turn the supply on. The pump must stay off. Press the ESP32's reset button:
   it must still stay off.
3. With water in the tub, send `p`. The pump should run, then stop with
   `current low` soon after the water is gone.
4. While it runs, measure volts at the pump. They should be within 0.3 V of the
   supply. If not, the MOSFET module isn't turning fully on from 3.3 V.
5. Send `a`. It checks the probe every 2 minutes. Pour in a cup of water and
   leave it alone. Do that five times. Pour only once the `probe` column has
   read `dry` for over 2 minutes since the last run: after `current low`, the
   sketch won't restart until a check finds the probe dry. If it never reads
   `dry`, that is the "never reads dry again" result from test 2.
6. Send `s` to stop.

| Pour | Started by itself? | Stopped by | Seconds run | Water left |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

It always stops at 60 seconds, printing `time limit`. If you see that, the stop
line is too low or the pump is still moving water.

## What the results decide

| Result | Sets |
|---|---|
| Test 1 readings | whether current can stop the pump, and at what amps |
| Best column in test 2 | where the printed holder puts the rods, and how high |
| Test 2 voltages | the "wet" line, and how much rod to leave bare |
| Test 3 run times | priming time, time limit, and how often to check |

The bench can't show fouling, corrosion, or weeks of grime. Those need the
finished probe in the bilge.

## Pictures

`python3 research/dry-bilge/bench-pictures.py` regenerates all three.
