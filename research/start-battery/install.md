# Start battery: the install

The smallest useful HALMET install, then the shunt added to it. Nothing here is fitted,
and nothing was measured on the boat. How the HALMET samples and sends is in
[halmet.md](halmet.md).

## Stage 1: five wires

![The HALMET on five wires](../../diagrams/electrical/start-battery-five-wires.svg)

| # | From | To the HALMET | Fuse |
|---|---|---|---|
| 1 | house 12 V + | power plug, pin 2 | 1 A at the tap |
| 2 | house 12 V − | power plug, pin 1 | |
| 3 | engine block | A/D input ground | |
| 4 | start battery + | A1 | 1 A at the battery |
| 5 | oil-pressure switch, on its lamp wire | D2 | |

**It gives:** resting, cranking and charging volts, and oil pressure as low or OK. The
alternator charges through the same cable, so it needs no wire of its own.
**It doesn't give:** amps, resistance or revolutions.

Firmware to change first:

- **A1 is read every 0.5 s,** which misses most of a crank.
- **The oil alarm is probably backwards.** It treats 12 V on the lamp wire as low
  pressure; the usual switch grounds that wire when pressure is low. A meter on the
  switch settles it.

## Stage 2: the shunt

Solace has a large brass shunt in the positive cable: battery on one side, starter and
alternator on the other. One chip on it reads cranking amps and charging amps, with no
heavy cable moved.

![The shunt added](../../diagrams/electrical/start-battery-shunt.svg)

| # | From | To | Fuse |
|---|---|---|---|
| 6 | shunt screw, battery side | INA228 `VIN+` | 0.5 A at the shunt |
| 7 | shunt screw, starter side | INA228 `VIN–` | 0.5 A at the shunt |
| 8 | INA228: 3.3 V, ground, SCL, SDA | HALMET I2C socket | |

![The INA228 hookup](../../diagrams/electrical/start-battery-ina228.svg)

- **The fuses are not optional.** Wires 6 and 7 are at battery positive, and the main fuse
  is far too big to protect them.
- **The positive side suits the chip.** Its inputs take [−0.3 to 85 V, whatever its own
  supply][ina228].
- **The onboard resistor comes off.** Adafruit's pages don't cover using an outside shunt, so
  this is proved on the bench first.
- **The VBUS jumper must be closed.** [Adafruit's guide][pinouts] says it ships open and
  [its board files][ada-pcb] say closed, so check with a meter.
- **Firmware:** the HALMET has no INA228 code yet. With `VIN+` on the battery side,
  cranking reads positive, and Signal K wants it negative.

**The catch.** Volts are measured against the HALMET's ground, so they include the drop in
the engine's negative cable. Resistance is then the battery plus that cable: good for a
trend, but a corroded cable can look like a tired battery.

## Check aboard

1. **The shunt's stamp,** amps and mV. Until it is read, 500 A / 50 mV is a guess. A wrong
   guess scales every amp figure by the same factor. No stamp: run a steady 10 A or more
   through it and compare with a clamp meter.
2. **Where the main fuse sits,** before or after the shunt. It is drawn before; either works.
3. **Which side the Victron charger's positive is on.** On the battery side its charging
   isn't counted, and state of charge will be wrong after shore power.
4. **Whether the oil-pressure switch works,** and which way it reads.

[ina228]: https://www.ti.com/document-viewer/INA228/datasheet
[pinouts]: https://learn.adafruit.com/adafruit-ina228-i2c-power-monitor/pinouts
[ada-pcb]: https://github.com/adafruit/Adafruit-INA228-PCB
