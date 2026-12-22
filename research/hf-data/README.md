# HF email from the Pi 5 through a software modem

**It can work, and one modem already reaches the internet: ARDOP.** The open version, ardopcf, is built for
the Raspberry Pi, and 153 public Winlink gateways listed it on HF on 2026-12-22. It is slow, about
1,000 bit/s on a strong path. The newer fast modems, open-hf-2800 included, reach a mailbox only through a
handful of volunteer gateways that Winlink has not approved.

**Recommendation: ardopcf to get mail, plus one fast modem beside it.** On today's evidence the fast one is
Data2G rather than open-hf-2800. Both plug into the same port of the mail program, so the bench can choose.

**Two gates come before any on-air test,** and neither is software. No amateur licence is on file, and whether
one IC-M802 may serve both marine and amateur use is open: see [HF licences](../hf-licensing/README.md).

Checked 2026-12-21 and 22. Sources, counts and method: [evidence.md](evidence.md). Nothing was run on a Pi or a radio.

| Term | Meaning |
|---|---|
| Winlink | Volunteer amateur-radio email network. A *gateway* is a shore station joining HF to the internet |
| Pat | Open-source Winlink mail program; runs on the Pi |
| VARA port | The network socket VARA offers mail programs. Other modems copy it. **Sharing the port does not make them talk to VARA on the air** |
| P2P | Two stations direct, no gateway, no internet |
| PTT | The line that makes the radio transmit |
| S/N | Signal-to-noise ratio, in dB |

## 1. What gateways accept today, and what runs on a Pi 5

HF gateways on Winlink's public list, 2026-12-22. "Stations" counts call signs.

| Modem | Stations | In and near North America | Runs on a Pi 5 |
|---|---|---|---|
| VARA HF | 364 | 259 | Only under Wine, with a different kernel. See below |
| **ARDOP** | 153 | 96 | **Yes, native**: ardopcf |
| Pactor | 139 | 84 | Out, on cost |
| Data2G, volunteer | 10 | 6 | Yes, native; its author says "with room to spare" |
| Mercury, volunteer | 6 | 3 | Yes, native |
| open-hf-2800, volunteer | 0 listed; 1 reported | 0 | Yes, native; no on-air report from a Pi found |

The volunteer modems are mostly listed under VARA's name, with a service code of their own. Data2G was at 16 stations on
2026-12-06 and 10 on 2026-12-22, so this can shrink.

**VARA on a Pi 5.** Closed source, for Windows, [$75](https://varamodem.com/) without the speed limit.

| Weakness | Fix | Size |
|---|---|---|
| Wine under Box64 refuses the Pi 5's normal kernel (16 KB memory pages) | `kernel=kernel8.img`, the 4 KB kernel, for the whole computer | One line and a reboot, but it changes the kernel under SignalK. Use a separate Pi |
| The one dated Pi 5 guide found (DL1GKK, 2026-04-05) uses 32-bit Bookworm and an old Wine, and records no contact made | Follow it on a spare Pi | 1 to 2 sessions |
| Needs a Windows screen, awkward unattended | Wait for the native Linux version its author says he is working on; no date | None |

VARA has the most gateways, so it is the fallback if ARDOP's cannot be reached. It does not belong on the boat's main computer.

## 2. What would get open-hf-2800 to a mailbox

**The project's own scope note is already out of date.** A user reports it installed at a Swiss gateway, HB9AK-1.
On 2026-12-21 he could hear it on 28.311 MHz but [could not connect](https://github.com/NT7S/open-hf-2800/issues/110).
A fix shipped the same day; no success has been reported yet.

| Route | What it takes | Size | Standing |
|---|---|---|---|
| **A willing gateway** | Ask a sysop already running volunteer modems to add it. The [community map](https://rmsradar.ku0hn.radio/) already has an `OPENHF` code | One message each | Best route. Winlink's team asked that experimental modems be tested P2P only, so a sysop may stop |
| **Our own gateway** | See the next table | 4 to 8 sessions, then upkeep | Possible; one shore station covers little of an ocean |
| **Winlink's approval** | Pass the acceptance standard, then "a Winlink Development Team decision" | Months, my guess; the author's job, not ours | We can supply bench results |

**Our own gateway**

| Need | Detail |
|---|---|
| Hardware | HF radio, antenna, sound interface, small computer, reliable power and internet at a shore site |
| Software | LinBPQ, which runs on a Pi and speaks the VARA port; at least two operators run open-hf-2800 with it |
| Licence | Amateur, General class, for the station |
| Frequencies | Unattended and wider than 500 Hz: only the segments in §97.221(b). On the lower bands: 3.585-3.600, 7.100-7.105, 10.140-10.150, 14.0950-14.0995 and 14.1005-14.112 MHz. Elsewhere 500 Hz or less, and only answering a call |
| Permission | A Winlink administrator must authorise the call sign |

**Winlink's acceptance standard** (Release 3, December 2026, as [reported by OH8STN](https://oh8stn.org/blog/2026/12/18/new-hf-modems-for-winlink-testing-acceptance-and-the-future-of-rms-gateways/); the document itself could not be opened):

| Requirement | open-hf-2800 today | Fix | Size |
|---|---|---|---|
| Speed: 110% of Pactor-4 at 20, 25 and 30 dB, in noise and in fading; **or** weak signal: 200 bit/s at 0 dB in fading | Best simulated rate 6,048 bit/s, just over 110% of Pactor-4's 5,378. At 0 dB, 292 bit/s without fading; no figure with it | Tune the slow gears | Large, upstream |
| Proposed limit: 99% of the power within 2.4 kHz | About 2.51 kHz, my calculation | Lower the symbol rate to 2,182 per second: 2.28 kHz, 91% of the speed by the project's own table | Large: breaks compatibility on the air |
| Independent test by the Winlink foundation (ARSFI) | None found | Submit it | The author's |
| Documented protocol and mail-program port | Both published | None | Done |

How earlier modes got in: ARDOP came from a member of the Winlink team in 2015. VARA came from an outsider and was built
into Winlink's own programs as a beta around 2018; it now has more gateways than ARDOP. No written standard from that time was found.

### Weaknesses of open-hf-2800, and the fix for each

| Weakness | Fix | Size |
|---|---|---|
| Three weeks old, 33 releases, essentially one author | Pin one version; keep a fork that builds. MIT licence allows it | 1 session |
| Never tested by outsiders beside other modems | Run it in our Stage 0; offer it to [hf-modem-bench](https://github.com/jjones9527/hf-modem-bench) | 1 session |
| No field report from a Pi. The launch failure (#106) is fixed in 0.6.1-beta.1 | Use the background service, which has no screen. Its code is tested on ARM at every change | Stage 0 |
| Its automated tests do not run the real Pat program | A test of two Pats over its built-in network link; send it upstream | 1 session |
| Wide signal fills 200 to 2,800 Hz | Radio in its 2.8 kHz e-mail filter, or its 500 Hz mode at about 160 bit/s | Setting; see section 3 |
| Only tested on two radios for signal width, with about 100 Hz to spare on one | Measure ours: Stage 3 | 1 session |
| Weak in 500 Hz and long-echo conditions (164 and 71 bit/s simulated) | Use ARDOP there | None |

### Why Data2G is ahead for now

| | open-hf-2800 | Data2G |
|---|---|---|
| Independent bench results | None | 420 of 420 messages delivered intact in fading; 1.6 to 3 times VARA's speed |
| At 0 dB in fading | Not measured | 274 to 360 bit/s |
| Signal width | 2.6 kHz | 2.4 kHz |
| Gateways listed | 0 | 10 |
| Protocol | "Frozen", three weeks old | Settles with 1.0, due 2026-12-27 |

Both are young, both copy the VARA port, and changing between them is a program swap. Mercury is left out for now:
its latest version talks only to itself.

## 3. Does the IC-M802 suit it

Mostly. Figures are from [Icom's manual](https://psicompany.com/man-prod-info/icom/icom_ic-m802_ssb_user_manual.pdf) unless noted.

| Item | Finding | Weakness and fix | Size |
|---|---|---|---|
| **Frequencies** | Transmit range omits the 80, 40, 30, 20, 15, 12 and 10 m amateur bands. A dealer describes a [three-key start-up](https://www.docksideradio.com/icom_802_programming.html) that opens "Ham" transmit | Try it into a dummy load, once licensed and §97.11 is answered. **Otherwise a separate amateur radio**, which settles this row, §97.11 and the filter at once | 1 session, or a purchase |
| Audio | AF/MOD socket (9-pin): in about 0.77 V, 600 Ω. ACC socket (8-pin): out 100 to 300 mV, in about 100 mV | AF/MOD's output is printed as 0.25 to 2.5 **milli**volts, perhaps a misprint. Measure it, or use ACC and set "Modulation input/output" to ACC | Part of Stage 2 |
| Sound interface | The Pi has no audio input | Isolated USB sound interface with a serial PTT line, and a cable | 1 session |
| Keying | Ground the SEND pin, in either socket | Key by the interface's RTS line. A serial command through Hamlib also works on paper, adding about 0.1 s at 4,800 baud | Setting |
| Frequency from Linux | [Hamlib](https://github.com/Hamlib/Hamlib/blob/master/rigs/icmarine/icm802.c) lists the IC-M802 as stable: frequency, mode, PTT, power, tuner. REMOTE socket, NMEA, address 08 | It cannot choose the filter or the e-mail mode. Set those by hand, once | Setting |
| Filter | AFSK mode (J2B) starts at **500 Hz** and opens only to 2.4 kHz. E-mail mode opens to 2.8 kHz, its default | Store the channels as e-mail channels. ARDOP and Data2G also fit 2.4 kHz. The manual calls these receive-type (IF) filters; the transmit width is not stated | Measure, Stage 3 |
| Power | 150, 60 or 20 W peak. Icom's [brochure](https://www.psicompany.com/man-prod-info/icom/Icom_IC-M802_brochure.pdf): "continuous transmission at full output power" | Use 60 W: gentler on the tuner, supply and distortion. My pick | Setting |
| Receive-to-transmit switching time | Not published | Measure. Modems allow a few tenths of a second | Stage 2 |

**A stuck transmitter is the real hazard.** ohf-modemd cuts off after 25 s and holds the line low at start, but a frozen Pi
cannot. Fix: a small hardware timer in the PTT line, about one session.

## 4. What the bench can prove without a transmitter

No licence is needed for any of this.

| Provable | Not provable |
|---|---|
| Pat, modem and Pi work together, and survive days beside SignalK | That a gateway answers |
| Messages arrive intact at a chosen S/N, with simulated fading | Real ionosphere, real interference |
| Sound interface levels, dropped audio | The radio's distortion and signal width |
| PTT line behaviour when a program, cable or the Pi dies | Interference from our transmitter into the Pi |
| **Receiving real gateways**, once the radio hears | Switching time under transmit power |

## 5. Is there a marine-band route

**Not today, and the barrier is the operator.** SailMail says using its radio stations "requires the member to
have a SSB and Pactor modem" ([page archived 2026-10-22](https://web.archive.org/web/20261022030833/https://sailmail.com/)).
No SailMail page found names a software modem.

- The marine rules do not name Pactor, but SailMail's US stations are licensed as *private* coast stations. The data rule quoted in
  HF licences covers *public* ones. Whether SailMail's licences would allow another modem was not checked.
- Fix: ask SailMail. One email. If yes, the ship licence already held would do and the amateur gates fall away.
- Our own marine shore station is not a hobby-sized project, and is not sized here.

## The plan

Two modems run side by side through Stage 1. **The second costs about one session**: Pat already supports both, on the same
cable and radio. Adding it later costs the same, but by then nobody has compared them. A third on the bench, so Data2G and
open-hf-2800 can be compared, is about half a session more.

Pass marks are my proposals, to be agreed before each stage. Sessions are guesses.

| Stage | Needs | One test, one number | Sessions | Teaches |
|---|---|---|---|---|
| **0. Software only** | Spare Pi 5, no radio. Virtual sound cable and a fading simulator | 19 of 20 messages of 5 kB intact, Pat to Pat, at 5 dB S/N with poor-path fading | 2 | Which fast modem to keep |
| **1. Real sound cards** | Two USB sound interfaces, cables, attenuator; the SignalK stack running | 0 audio dropouts in a 60-minute exchange | 1 | Whether the Pi can do both jobs |
| **2. Radio, receive only** | IC-M802 receiving ([steps 1 to 4](../hf-radio/README.md)), an antenna, hardware PTT timer into a test lamp | Transmissions from 3 different ARDOP gateways decoded in 24 hours | 2 | Audio path, levels, frequency control, local noise |
| **3. Dummy load** | Radio on its final supply, 150 W load, second receiver. Aboard and afloat on a marine band under the ship licence, or under an amateur one | Signal no wider than 2,800 Hz (26 dB down) at 60 W | 1 | Filter, distortion, interference to the Pi |
| **4. First mail** | **General licence, §97.11 answered**, working antenna, Winlink account | One message to an ordinary email address and one back, within 5 attempts at the dock, by ARDOP | 1 | The whole chain |
| **5. Real use** | Stage 4, boat at anchor or under way | **14 of 20 scheduled sessions deliver a 2 kB message within 30 minutes, over two weeks** | 2, plus the wait | Whether it is worth having |

**Stage 5 is the test that means going without.** Before calling it failed, repeat it once with the other modem or with
VARA on a spare Pi. If that also misses 14 of 20, HF data comes off the boat. Failures earlier have a fix: another
modem (0, 1), another radio (2, 3), another gateway (4).

The fast modem's own trial runs beside Stage 4: the same exchange through a gateway that lists it. If none answers, it
stays for P2P only.

Stages 0 to 2 need no licence and can start now. They cost about 5 sessions plus two sound interfaces.
