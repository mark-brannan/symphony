# HF radio back to service

Icom IC-M802, tuner of unknown model, backstay antenna. Disconnected as of 2026-12-21; the link to the
backstay was removed because of damage. Nothing here has been checked aboard. Figures were compared with
their sources on 2026-12-22, except where a line says otherwise.

## What stands between the boat and a working HF radio, in order

1. **Find out what is there.** The tuner's label decides the control cable, the radio's tuner setting and
   the manual. Fill in the table below first.
2. **Prove the radio receives**, on a bench, before spending anything on the antenna.
3. **A fused DC feed good for 30 A** with little voltage drop.
4. **A new wire from tuner to backstay**, once the damage is understood.
5. **An RF ground at the tuner.** Without one the tuner "does not properly operate"
   ([AT-140 manual][at140], p. 4).
6. **Transmit tests in steps**: dummy load, then tuner and antenna at low power, then a short on-air test.

Transmit on 4 MHz and up only. The ship licence lacks the 2 MHz band, so not 2182 or 2187.5 kHz except in
distress. Afloat at the dock is fine; hauled out and at home are not. Details: [HF licences](../hf-licensing/README.md).

## Inventory, to fill in aboard

| Item | What to record | Why | Found |
|---|---|---|---|
| Transceiver (main unit) | Serial number, corrosion, 30 A fuse in the DC lead | Icom needs the serial for service questions | |
| Control head, speaker, microphone | Present? Cracks at both ends of the mic cord | Mic cords fail there ([one owner's report][l38mic]) | |
| Head-to-radio cable | Present? Length | Icom part OPC-1106 | |
| DC lead | Present? Length, wire size, where it ends | Icom's lead must not exceed 3 m | |
| Tuner | **Model on the label**, water inside the case, terminal corrosion | Decides items 1 and 4 | |
| Coax, radio to tuner | Type printed on the jacket, connector condition | | |
| Tuner control cable | Number of wires, shield, connectors at each end | | |
| Backstay insulators | How many, condition, **distance between them** | Sets which bands tune | |
| Lower insulator | Height above deck | Transmit voltage within reach of crew | |
| Damaged link | Which part, and how: chafe, corrosion, burn, impact | A burn points at the tuner or ground too | |
| RF ground | Copper strap? Where it goes. Plate or shoe on the hull? | May already exist | |
| House battery | Fuse at each battery: type, amps, interrupt rating | See DC feed | |

## Tuner to backstay

| Step | Figure | Source |
|---|---|---|
| Antenna length between insulators | 7 to 37 m (23 to 120 ft) | [AT-140][at140] p. 2, [IC-M802][m802] p. 63 |
| Shortest length that will tune | 7 m from 1.6 MHz; 3 m from 4 MHz | [AT-140][at140] p. 3 |
| Lengths to avoid | Multiples of a half wave: 150 / MHz, in metres | [AT-140][at140] p. 3 |
| Wire | GTO-15 high-voltage lead-in | [IC-M802][m802] p. 63 |
| Run | Short; tuner as close to the antenna as possible | [Icom slides][slides] |
| Beside the stay | Held off "a few inches" | [Icom slides][slides] |
| At the backstay | Stainless hose clamps | [IC-M802][m802] p. 63 |
| At the tuner | Crimped ring terminal, cap, then self-fusing rubber tape | [AT-140][at140] p. 6 |

Lengths that tune badly, by the formula at 8.3, 12.3, 16.4 and 22.0 MHz: 18.1 m, 12.2 m, 9.1 and 18.3 m, and
13.6 m. Icom gives 15 m as trouble-free from 1.6 to 25 MHz.

The wire is part of the antenna and carries the same voltage: "NEVER touch the antenna element while tuning
or transmitting". Cover or fence off anything within reach of the cockpit.

| | AT-130 | AT-140 |
|---|---|---|
| Control cable for this radio | OPC-1147 ([service manual][at130sm], Specifications). The radio's manual (p. 56) says OPC-566, but that plug has 4 pins and the radio's socket has 6 | OPC-1147/N ([AT-140][at140] p. 5) |
| Or make one | Radio pin 1 KEY, 2 START, 3 13.6 V, 4 E (service manual, "Connection") | 4 × 14 AWG, shielded: black E, red 13.6 V, white START, green KEY, shield to GND |
| Radio setting | "AT-130/E" | "AT-140" (default) |
| Rated power | 150 W peak, 100 W continuous ([service manual][at130sm], Specifications) | Same (p. 10) |

A tuner of another make needs its own manual; Icom says only "some" work with this radio.

## RF ground

| Option | For | Against |
|---|---|---|
| Existing strap, if one is found sound | No haul-out | Unknown until traced |
| Strap to one bronze through-hull or metal water tank | Icom: "acceptable"; no haul-out | Must connect to sea water |
| Quarter-wave wires below the tuner | Cheap, reversible, no haul-out | 4 MHz needs 18.2 m; the boat is 11.6 m |
| External ground plate | Icom: "best" | Haul-out and a hull hole |

**Recommendation: strap and wires together.** Icom recommends both ([slides][slides]). The wires cover the
upper bands; the strap carries 4 MHz, where a straight quarter wave does not fit. Fit a plate only if the tests fail
and the boat is out of the water anyway.

- Strap: copper, 50 to 75 mm (2 to 3 in) wide, as short as possible. Tuner and radio go to the **same single
  point**, each by its own strap ([IC-M802][m802] p. 55). Avoid strap lengths near a quarter wave ([slides][slides]).
- Fit a DC block in each strap: 0.15 µF capacitors across a gap. It passes radio energy and stops galvanic
  current ([slides][slides]).
- Wire lengths: 12.1 m (6 MHz), 9.0 m (8), 6.1 m (12), 4.6 m (16). Straight, level, far ends insulated.
- Never to gas pipe or fuel tank. Engine block and battery negative are "undesirable".
- Keel: the IC-M802 manual recommends it; the [AT-130 manual][at130gnd] warns that keel bolts can cause
  noise or electrolysis. Use another point first.

## DC feed

Icom's figures ([IC-M802][m802] pp. 55, 60, 66): 13.6 V ±15% (11.6 to 15.6 V), 30 A typical at full power,
3.0 A receiving, 30 A fuse in the lead. Its lead is for runs up to 3 m; beyond that "#6 or similar", 6 m at most.

ABYC E-11 puts electronic equipment under the 3% drop limit. Wire = 10.75 × amps × feet ÷ volts dropped, from
the [2003 edition][e11], the one free to read. Inputs: 30 A, 12 V. **The lengths are assumptions**; use there
and back, along the wire.

| Round trip | 3% (0.36 V) | 10% (1.2 V) | Drop with 6 AWG |
|---|---|---|---|
| 10 ft | 10 AWG | 14 AWG | 0.12 V |
| 20 ft | 6 AWG | 12 AWG | 0.25 V |
| 30 ft | 4 AWG | 10 AWG | 0.37 V |
| 40 ft | 4 AWG | 8 AWG | 0.49 V |
| 60 ft | 2 AWG | 6 AWG | 0.74 V |

Sizes are E-11 Tables X and XI. Use the 3% column. Icom's #6 at its 6 m limit (40 ft round trip) drops about 4%.
Negative wire the same size as positive. Crimped terminals.

**Fuse.** A lithium battery can feed a short with thousands of amps. A fuse must be able to break that
current, or it can fail without stopping it. The rating is the *interrupt rating*, separate from its amps.

| | Figure | Source |
|---|---|---|
| Short-circuit current of these batteries | **Missing**; not on the maker's sheet | [ECO-WORTHY 280 Ah][eco] |
| Low-side estimate from that sheet | Over 10,000 A each: 12.8 V ÷ "≤1.2 mΩ" | Calculated; the sheet is for a version without Bluetooth, not the one aboard |
| E-11 (2025) rule when it is missing | 5,000 A per 100 Ah: 14,000 A each, 28,000 A for both | [Panbo][panbo], reporting the standard |
| Class T fuse | 20,000 A at 160 V DC, 15 to 600 A sizes | [Eaton Edison TJN data sheet][classt] |

- One Class T fuse **at each battery**, within 7 in of the post, or up to 72 in if the wire is sheathed
  throughout (E-11). Each breaks its own battery's 14,000 A. One fuse for both would face 28,000 A, over its rating.
  E-11 (2025) also calls for one at each battery in a bank over 500 Ah ([Panbo][panbo]); this bank is 560 Ah.
- A fused branch for the radio where it leaves the bus: 40 A, Class T, my pick. That sits above the radio's
  own 30 A fuse and far below what 6 AWG can carry (120 A).
- At the bus the 28,000 A question returns. The maker's figure, less cable resistance, settles it.
- Keep Icom's 30 A fuse in the lead. It protects the radio. Its interrupt rating is not in Icom's manuals,
  so do not count on it against the battery.
- Do not count on the battery's own electronics to clear a short.
- The radio's frequency oven draws current whenever DC is connected, even switched off (p. 54). Fit a switch.

## Bench test

Yes, off the boat, **receive only**. Transmitting at home, even into a dummy load, is covered by no licence held today.

| Test | Supply at 13.6 V |
|---|---|
| Receive | 5 A or more (3.0 A drawn; the margin is mine) |
| Transmit, aboard and afloat | 30 A or more, or the finished DC feed |

Needed: main unit, control head, its cable, speaker, DC lead, and any few metres of insulated wire as an
antenna. Leave the microphone unplugged so nothing can key it.

## Test order

Stop at the first fail. Wait 5 minutes after connecting power for the frequency to settle.

| # | Step | Pass | Fail means |
|---|---|---|---|
| 1 | Bench: power on | Display lights, no fuse blows | Fuse, lead or radio |
| 2 | Bench: listen to WWV on 5, 10, 15 MHz | Voice time heard on one of them | Try after dark and outdoors before blaming the radio |
| 3 | Aboard, power off: meter the feed | Right polarity, no short | Rewire |
| 4 | Aboard: receive on the backstay | WWV louder than on the bench wire | Feed, insulators or coax |
| 5 | 50 Ω dummy load rated 150 W or more, on the radio's main antenna socket; low (20 W), mid (60 W), high (150 W) | At high power: 11.6 V or more at the radio, drop within 0.36 V, no "SWR" on the display | DC feed, or the radio |
| 6 | Tuner and antenna: press TUNE on 4, 6, 8, 12, 16 MHz | "TUNE" stays lit | Bypassed after 15 s: ground, feed wire, or a half-wave length |
| 7 | Low, then mid, then high power on each band | No "SWR", no tingle from the mic, nothing else aboard misbehaves | RF ground; see Interference |
| 8 | On air: 4146 kHz, ship-to-ship simplex, short test | Another station reports clear speech with nothing cut off | See Known fault |

Steps 5 to 8 are transmissions, dummy load included: aboard, afloat, on marine bands. Keep steps 5 to 8 off
the distress and DSC frequencies. On air: listen first, say the call sign and "test", stay under 10 seconds,
wait a minute before repeating, end with the call sign
([47 CFR 80.101](https://www.ecfr.gov/current/title-47/section-80.101)).

**When a licensed technician is needed.** [80.169(a)](https://www.ecfr.gov/current/title-47/section-80.169)
covers "all adjustments of radio transmitters" during installation or servicing "which may affect the proper
operation of the station". These need a General Radiotelephone licence holder doing or supervising them.

| Covered | Not named by the rule | Not settled by its text |
|---|---|---|
| Anything in the service manual's adjustment section: power, frequency, modulation | Running wire and coax, mounting, strap, fuses; receiving; pressing TUNE in normal use | Choosing the tuner type in the radio's menu |

The middle column is my reading of the text, not an FCC statement.

**Known fault: clipping.** Some IC-M802s cut out parts of speech when the antenna match is poor. Icom
acknowledged it and announced a modification, which helps only with a sound antenna
([Ocean Navigator](https://oceannavigator.com/?p=45276), read as a search extract; the page no longer opens).
Icom's own notice was not found, nor which serial numbers it covers. Ask Icom with the serial number.

## Interference when transmitting

Icom warns that 150 W "can really get into shipboard electronics" and that poor RF grounding can cause
"bizarre behavior of automatic pilots". Raymarine asks for [2 m between its equipment and SSB
radios][ray]. No figure was found for the Pi or for NMEA 2000, so test them.

| Watch during step 7 | How | Pass |
|---|---|---|
| Autopilot, if one is fitted | At the dock, drive disengaged, then in standby | No movement, no heading jump |
| NMEA 2000 | Error counts on the Pi before and after: `ip -s -d link show can0` | No rise |
| SignalK | Depth, GPS, battery values | No gaps or jumps |
| The Pi | Uptime and USB devices before and after | No reboot, nothing dropped |
| Bilge pump, alarms, battery monitor | Watch and listen | No false trips |

If something fails, in order: improve the RF ground; move cables away from the feed wire and tuner; add
clip-on ferrites at the affected box; lower the power. Until the autopilot passes on every band, hand-steer
when transmitting.

The other direction, noise into the receiver: switch everything off, then on one at a time. Then disconnect
the antenna; noise that stays is coming in through the power wires ([slides][slides]).

## What receiving alone gives

Needs steps 1 to 4 only. No licence.

| | Dial, USB kHz | When (UTC) |
|---|---|---|
| Time: [WWV][wwv] | 5000, 10000, 15000, 20000, 25000 | Always |
| [Coast Guard voice weather][uscg], Point Reyes | 4426, 8764, 13089 | 0430, 1030 |
| Same | 8764, 13089, 17314 | 1630, 2230 |
| [Weatherfax][rfax], Point Reyes | 4344.1, 8680.1, 12784.1, 17149.3, 22525.1 | Starts 0140, 0655, 1120, 1400, 1820, 2320 |

Weatherfax dials are the published frequencies less 1.9 kHz. 4 MHz runs 0140 to 1608 only, 22 MHz 1840 to 2356.

**Do not buy anything for weatherfax yet.** The Weather Service proposed ending all five US stations "towards the
end of 2026" ([notice][pns]). Its [list of changes](https://www.weather.gov/notification/) showed no decision as of
2026-12-21. The charts stay on the internet.

## Tasks, one work session each

Titles are for Joplin's Symphony notebook. None has been added.

| # | Title | Done when |
|---|---|---|
| 1 | Photograph and list the HF radio parts | The inventory table is filled in, tuner label included |
| 2 | Measure the backstay between its insulators | Length written down, both insulators photographed |
| 3 | Trace the HF ground strap | Its end point is known, or it is known to be missing |
| 4 | Bench-test the HF radio on receive | WWV heard, or the fault written down |
| 5 | Ask ECO-WORTHY for the battery's short-circuit current | A figure in amps, or a refusal, in writing |
| 6 | Measure the DC run for the HF radio | Round-trip feet written down, wire size read from the table |
| 7 | Check the fuse at each house battery | Type, amps and interrupt rating written down |
| 8 | Run and fuse the HF radio's DC feed | Right polarity and battery voltage at the plug |
| 9 | Mount the HF radio and control head | Secure, and 1 m or more from the compass |
| 10 | Test or replace the coax and tuner control cable | Each wire continuous end to end, none shorted |
| 11 | Fit the HF ground strap and DC block | Strap runs from tuner to one sea-water point |
| 12 | Lay the quarter-wave ground wires | One per band, far ends insulated |
| 13 | Fit the new wire from tuner to backstay | Clear of metal, taped, out of reach |
| 14 | Listen on the backstay | WWV and a voice forecast heard at the dock |
| 15 | Transmit into a dummy load at the dock | Step 5 passes, voltages written down |
| 16 | Tune the antenna on each HF band | Step 6 passes, by band |
| 17 | Check the boat's electronics while transmitting | Interference table filled in, by band |
| 18 | Make a short on-air HF test | One signal report written down |

1 to 7 can be done in any order. 15 to 18 also clear the way for the software modem.

[at140]: https://www.icomfrance.com/uploads/files/produit/not-AT-140_ENG_IM_6-en.pdf
[at130sm]: https://www.hisse-et-oh.com/store/medias/sailing/5dd/1e0/fd3/original/5dd1e0fd39819f3668dd13da.pdf
[at130gnd]: https://www.manualslib.com/manual/514351/Icom-At-130.html?page=5
[m802]: https://psicompany.com/man-prod-info/icom/icom_ic-m802_ssb_user_manual.pdf
[slides]: https://icomamericasupport.zendesk.com/hc/en-us/article_attachments/35050922948884
[l38mic]: https://www.latitude38.com/lectronic/icom-mic-check/
[e11]: https://law.resource.org/pub/us/cfr/ibr/inc/ansi/abyc.e-11.2003.pdf
[eco]: https://cdn.shopify.com/s/files/1/0253/9752/6580/files/1100700071_12V_280AH_Data_Sheet.pdf
[panbo]: https://panbo.com/abyc-publishes-updated-battery-and-electrical-standards/
[classt]: https://elliottelectric.com/Media/TJN200-EDN
[ray]: https://docs.raymarine.com/81397/en-US/latest/EMCInstallationGuidelines-03346B5C.html
[wwv]: https://www.nist.gov/time-distribution/radio-station-wwv
[uscg]: https://www.weather.gov/marine/uscg_broadcasts
[rfax]: https://www.weather.gov/media/marine/rfax.pdf
[pns]: https://www.weather.gov/media/notification/pdf_2026/pns26-48_commentsHF__RadioFax_Broadcast.pdf
