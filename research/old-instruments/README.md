# Old instrument wiring: what each wire was

Three units came off the boat: a B&G Hornet 4 (wind and boat speed), a B&G Hecta
(depth) and the connector unit of an Autohelm 6000 autopilot. This page says what
each wire in them did, so that the cables still aboard can be identified.

Compiled 2026-12-30 from the owner's photos, the makers' manuals and one old hand
note. Nothing has been metered. *Guess* marks what no source states.

**None of the wiring seen here is NMEA 0183.** The sensors wire straight to their
own display, and the displays feed B&G's own repeaters. The Autohelm's A1–A5
blocks are its own serial bus. A SignalK box cannot read any of these cables
without a converter;
[one was sold for the Hornet 4](https://www.tinleyelectronics.com/documents/Hornet%20NMEA-USB.pdf).

## Which cable is it?

| Colours in the cable | What it is | How sure |
|---|---|---|
| black, violet, orange, blue, green, red, with yellow unused | Hornet wind cable, if it runs to the mast | sure at the forward water tank |
| the same seven colours | B&G cable to cockpit dials or repeaters, if it runs aft | sure of the cable type; the run is unknown |
| red, blue, bare screen | boat speed **or** depth sensor; same colours on both | tell them apart with a meter, below |
| brown, blue | 12 V supply to a B&G display: brown +, blue − | sure |
| red, green, yellow, blue, bare screen | Autohelm compass; the same cable was also reused for A2 and for power | sure of the compass, by its terminals |
| red, blue, green, bare screen | Autohelm control head or navigation interface | sure of the block, not of the device |
| red, black in a white sheath | Autohelm clutch, **with the colours swapped** | read from one photo |

## Wind: the old hand note is explained

The [terminal board by the forward water tank](../../diagrams/electrical/circuit-inventory.md#terminal-board-by-the-forward-water-tank)
is B&G's mast junction. The installation sheet draws one there and says "connect
like colours together (yellow core not used)". The note says the colours match
through to the nav station, and yellow is "N.C.". It is not the depth sensor.

| Wire | Hornet terminal | Board position, from aft | Job |
|---|---|---|---|
| black | 3 | 7 | 0 V |
| violet | 4 | 3 | wind speed pulses |
| orange | 5 | 6 | supply to the masthead unit, from the Hornet |
| blue | 6 | 5 | wind angle |
| green | 7 | 4 | wind angle |
| red | 8 | 8 | wind angle |
| yellow | none | 9 | unused |

Terminals and colours are from the Hornet 4 sheet and match the photos. The jobs
are from B&G Service's list for its other masthead units, which uses the same six
colours; that they hold for this one is a *guess*, a strong one.

**Do not put 12 V on orange.** B&G lists 6.5 V on that wire for some units and
12 V for others, and does not list this one.

## Hornet 4, serial 5102924

| Terminals | Cable | In the photos |
|---|---|---|
| 1 blue, 2 red | boat speed sensor; screen cut off, not connected | wired |
| 3–8 | masthead, as above | wired |
| 9 blue −, 10 brown + | supply, 9–30 V, 200 mA with three dials | wired |
| 11 yellow, 12 green, 13 blue, 14 orange, 15 red, 16 violet, 17 black | digital repeaters, and log pulses on 16 with 17 as ground | wired |
| 18 green, 19 blue, 20 red, 21 violet, sharing 22–24 | boat speed and magnified wind dials | 18–21 empty |
| 22 black, 23 orange, 24 yellow, 25 red, 26 violet, 27 green, 28 blue | wind speed and 360° wind dials | wired |

So the boat had at least one wind dial, and something on the repeater cable.

## Hecta, serial 5301532

| Terminals | Cable | In the photos |
|---|---|---|
| 4 blue, 5 red, 6 screen | depth sensor | wired, screen connected |
| 7 blue, 14 brown | external alarm | empty |
| 9 blue −, 10 brown + | supply, 12–24 V | wired |
| 14 orange, 15 blue, 16 black, 17 yellow, 18 green | digital repeater | wired; red and violet cut off, as the diagram has it |
| 21, 22, 24, 26, 27 | dials | empty |

## Autohelm 6000 connector unit

The handbook's Fig. 30 is this board: same blocks, labels and coloured dots. A
white dot is the cable screen.

| Block | Dots in order | In the photos |
|---|---|---|
| FLUXGATE (compass) | white, red, green, yellow, blue | wired, colours match |
| VANE | white, red, green, blue | empty: the autopilot had no wind vane of its own |
| A1 | white, red, blue, green | wired, colours match |
| A2 | white, red, blue, green | screen, blue and green in; **red looks out of its clamp**; yellow cut short |
| A3, A4, A5 | as A1 | empty |
| ALARM | brown +, blue − | empty |
| POWER | blue −, brown + | blue and green together on −, red and yellow together on + |
| CLUTCH | brown +, blue − | **black on +, red on −** |

**Do not trust red as + on the clutch cable.** Its far end should reach the
drive's brown and blue clutch wires.

## The two loose ends

| End | Best guess | Why | What settles it |
|---|---|---|---|
| six colours, no yellow in view | wind cable | exactly the six colours the wind circuit uses | where it runs; the dial and repeater cables have the same colours |
| red and blue, braid trimmed back | boat speed, slightly over depth | the Hornet sheet cuts this screen off, while the Hecta needs it; the owner recalls "depth" or "possibly just the (broken) paddlewheel for speed" | ohms, red to blue |

B&G gives 7k–10k ohms through the Hornet's speed sensor and its cable. A depth
sensor should read open (*guess*, from how such sensors are built). An open
reading does not prove depth, because a cut cable reads open too.

## Open

| Question | Who | Changes what |
|---|---|---|
| Are the units to be used again, or only the cables identified? | owner | whether bench-testing them is worth anything |
| Is the masthead wind unit still up, and is its cable whole? | owner, aboard | whether seven small wires up the mast are free |
| Which loose end is which, and where does each run? | owner, aboard | this page's last guesses |
| Where was the autopilot compass mounted? | owner, aboard | a spot once chosen for being away from iron |
| What was on A1 and A2? | owner, aboard | whether a control head is still at the helm |
| Is A2's red loose, and is the clutch pair swapped? | owner, workshop | only matters if that box or cable is reused |
| Put the answers here and in `circuit-inventory.md`; move the old sensors out of "NMEA 0183 devices" in `systems/electrical.md` if the owner agrees | agent, after | the records |
| What voltage does orange carry on this masthead unit? | agent, only if it is reused | whether it can be powered safely |

## Sources

- [Hornet 4 handbook, with a photo of the installation sheet](https://web.archive.org/web/2010/http://www.bandg.com/pdfs/hornet4.pdf):
  terminals and colours on the last page, ohms in 4.3.4, supply in 1.3.2.
- [Hecta handbook](https://www.usna.edu/Sailing/_files/documents/lectures/navy44/techmanuals/sihecta.pdf), diagram 6.6.
- [B&G Service, masthead unit colours and tests](https://ha2.hisse-et-oh.com/store/medias/sailing/5dd/2c3/af3/original/5dd2c3af39819f3668e93b13.pdf).
- [Autohelm 6000 handbook](https://www.olaje.com/documentos/AutoHelm6000SternDrive.pdf), section 2.3 and Fig. 30.
- The owner's 11 photos, and copies of these manuals, are in the private state
  repo, `state/symphony/old-wiring-notes/`.
