# Evidence for the HF data page

Supports [README.md](README.md). Read 2026-12-21 and 2026-12-22. Code was read, never run.

## Gateway counts

Three sources agree in size.

| Source | Date | VARA HF | ARDOP |
|---|---|---|---|
| Winlink's list as served by [RMS Radar](https://rmsradar.ku0hn.radio/), an unofficial map that reads Winlink's public API | 2026-12-22, about 05:50 UTC | 1,242 channels, 364 stations | 565, 153 |
| Copy built into [Pat](https://github.com/la5nta/pat), `internal/cmsapi/gateway_status.json.gz` | 2026-12-06 | 1,262, 364 | 446, 122 |
| A developer's rows in Pat, [OpenX6X00 #418](https://github.com/Guru-RF/OpenX6X00/pull/418) | early December 2026 | 1,243 | 445 |

Counted: service code `PUBLIC`, frequency under 30 MHz, one station per base call sign, one channel per
frequency-and-mode entry. A station can offer several modes. "In and near North America" is a box from
15 to 72° N and 50 to 170° W. The list shows what sysops advertise, not what answers. The jump in ARDOP between the two
dates is unexplained.

Re-read the same day at 21:27 UTC: VARA HF 1,226 channels and 360 stations, ARDOP 552 and 152, Data2G 40 and 8, Mercury 9 and 5.
The counts move by a few stations within a day.

ARDOP stations by band, 2026-12-22: 80 m 107, 40 m 132, 30 m 67, 20 m 88, 17 m 21, 15 m 24, 12 m 7, 10 m 21.
(80 m is everything listed at 3 MHz.)

| Volunteer code | 2026-12-06 | 2026-12-22 |
|---|---|---|
| DATA2G | 59 channels, 16 stations | 41, 10 |
| MERCURY | 12, 7 | 11, 6 |
| AETHER | 3, 1 | 3, 1 |
| XARA | none | 1, 1 |
| IONHF | 1, 1 | 1, 1 |
| OPENHF | not in the copy | 0 |

winlink.org refuses automated reading, so its pages are cited only through others. The dated reports in
[OH8STN's December review](https://oh8stn.org/blog/2026/12/07/ham-radio-data-modes-for-emergency-communications-december-2026/)
agree: no new modem had official support by 2026-12-07.

## Modem speeds, measured by someone other than the authors

From [hf-modem-bench](https://github.com/jjones9527/hf-modem-bench), November and December 2026: two Winlink Express
stations through a hardware channel simulator. Bits per second of message delivered, whole session included.

| S/N, no fading | ARDOP 1.0.2.9 | VARA HF 4.9.1 | Data2G 0.5.1 |
|---|---|---|---|
| 20 dB | 1,175 | 2,938 | 4,574 |
| 10 dB | 417 | 1,019 | 1,657 |
| 5 dB | 173 | 534 | 956 |
| 0 dB | 89 | 161 | 529 |

| Fading, simulator setting | VARA HF | Data2G |
|---|---|---|
| Poor path, 20 dB | 1,221 and 1,298 | 3,216 and 3,225 |
| Poor path, 0 dB | 136 and 136 | 360 and 347 |
| Good path, 0 dB | 115 and 111 | 274 and 297 |
| Delivered intact, all fading runs | 420 of 420 | 420 of 420 |

- ARDOP 1.0.2.9 corrupted 6 of 328 messages, all caught by Winlink. It delivered nothing at -6 dB.
- These are ARDOP's Windows version; ardopcf was not on the bench. Its author's goal is to stay
  [compatible with it](https://github.com/pflarue/ardop/blob/master/docs/About_Ardop.md).
- An unreleased ARDOP with a new "Burst" mode ran 4 to 5 times faster on the same bench. ardopcf does not have it. If gateways move
  to it and drop the old mode, the ARDOP route closes until ardopcf follows. Nothing found says they will drop it.
- open-hf-2800 is not in the bench.
- Data2G's 2.4 kHz channel, and its protocol settling with 1.0 on 2026-12-27, are from its [README](https://github.com/arodland/Data2G).

open-hf-2800's own figures come from its [simulator](https://github.com/NT7S/open-hf-2800/blob/main/docs/19-gap-to-capacity-white-paper.md)
with incompressible data: 6,048 bit/s at 26.7 dB and 292 at 0 dB without fading; 2,159 at 13.2 dB moderate fading; 164 in
500 Hz at 7 dB; 71 with a 5 ms echo. A different bench and S/N scale from the table above, so not directly comparable.

## Signal width of open-hf-2800

| Measure | Value | Basis |
|---|---|---|
| 26 dB width, the FCC's definition | 2,585 to 2,603 Hz ideal; 2,631 to 2,711 Hz on an IC-7300 | [Project docs 13 and 14](https://github.com/NT7S/open-hf-2800/blob/main/docs/14-part97-spectrum-compliance.md) |
| 99% power width | 2,508 Hz | Calculated: 2,400 symbols per second, root-raised-cosine, roll-off 0.15. The same method gives 2,603 Hz for the 26 dB width, matching the project |
| 99% at 2,182 symbols per second | 2,280 Hz | Same calculation |

The standard's 2.4 kHz figure is described as "proposed". Whether it would bind is unknown.

## open-hf-2800, from its code and issues

At commit `e3acda4`, 2026-12-21. Repository created 2026-12-01; 305 commits, 272 by one author.

| Claim | Where |
|---|---|
| VARA port accepts `MYCALL`, `LISTEN`, `CONNECT`, `BW500/2300/2750` and more; default 8300 and 8301 | `native/crates/ohf-modemd/src/winlink.rs` |
| PTT by Hamlib's rigctld, FLRIG, serial RTS or DTR, Icom CI-V, Kenwood, or VOX | `native/crates/ohf-rig/src/ptt.rs` |
| Frequency set and read through rigctld | Same file |
| RTS and DTR put low when the port opens | Same file, `open_serial_lines_low` |
| Transmit cut off after 25 s by default (`--tx-timeout`) | [Operator setup guide](https://github.com/NT7S/open-hf-2800/blob/main/docs/08-operator-setup-guide.md) |
| ARM tests at every change; ARM release built against glibc 2.35 | `.github/workflows/ci.yml`, `release.yml` |
| No automated test uses the real Pat | No match for Pat in the test code or workflows |
| On-air use with LinBPQ over the VARA port | Issues [#57](https://github.com/NT7S/open-hf-2800/issues/57), [#62](https://github.com/NT7S/open-hf-2800/issues/62) |
| A gateway's call sign must be authorised by a Winlink administrator | [RMS Radar's gateway guide](https://rmsradar.ku0hn.radio/gateway.html) |
| LinBPQ as a Winlink gateway, with a password and a link to Winlink's servers | [LinBPQ guide](https://www.cantab.net/users/john.wiseman/Documents/LinBPQ_RMSGateway.html) |
| Gateway HB9AK planned it on four radios | Issue [#105](https://github.com/NT7S/open-hf-2800/issues/105) |
| Its service cannot use desktop audio; needs a direct `hw:` device | `packaging/linux/modemd.env.example` |

The published packages are Debian ones. A HaLOS card on Debian 13 is new enough for both open-hf-2800 (glibc 2.35) and Data2G
(glibc 2.38, read from the ARM build of 1.0.0-beta4).

## VARA on a Pi

| Claim | Who | Date |
|---|---|---|
| "Incompatible with Wine (x64) with Box64" on a 16 KB kernel; offers `kernel=kernel8.img` | [Pi-Apps installer](https://github.com/Botspot/pi-apps/blob/master/apps/Wine%20(x64)/install-64) | Read 2026-12-22 |
| Runs on a Pi 5 with 32-bit Bookworm, Wine 8.0, Box86, Visual Basic 6 runtime. Gives no test result | [DL1GKK](https://dl1gkk.com/winlink-raspberry-pi-5-vara-pat-ipad-guide/); written with an AI's help, by its own note | 2026-04-05 |
| Failure at the VARA install step on a Pi 5 | One user, [forum post](https://groups.io/g/KM4ACK-Pi/topic/vara_in_dec2023_on_a_pi/102983790), seen as a search extract | Thread from December 2023 |
| "$75 USD ... a permanent license"; "working in a VARA multiplatform to have native macOS and Linux" | [varamodem.com, archived](https://web.archive.org/web/20261119210949/https://varamodem.com/) | 2026-11-19 |

XARA, an open copy that talks to real VARA stations, was dropped by its anonymous author in November 2026. Forks exist
for Windows and Android ([OH8STN](https://oh8stn.org/blog/2026/11/10/vara-or-open-source-xara-what-do-you-think/)).
That page calls the legal footing of some forks a gray area. It would open VARA's 364 stations to a Pi without Wine. Not recommended
until someone maintains a Linux version and that question is answered.

## IC-M802

| Item | Manual page or source |
|---|---|
| Transmit ranges: 1.6-2.9999, 4.0-4.9999, 6.0-6.9999, 8.0-8.9999, 12.0-13.9999, 16.0-17.9999, 18.0-19.9999, 22.0-22.9999, 25.0-27.5 MHz | Specifications |
| J2B filter: 2.4 kHz, 1.0 kHz, 500 Hz (default) | Initial set mode |
| E-mail filter: 2.8 kHz (default), 2.4 kHz, 500 Hz | p. 48 |
| Modulation input/output: AF/MOD (default), ACC, MIC | Initial set mode |
| ACC pins: 2 ground, 3 SEND, 4 in (100 mV, 5 kΩ), 5 out (100-300 mV, 4.7 kΩ) | p. 61 |
| AF/MOD pins: 1 and 2 in (0.77 V, 600 Ω), 4 and 5 out, 8 SEND | p. 62 |
| REMOTE: NMEA (default) or RS-232C; address 08 | Initial set mode, p. 62 |

Of the amateur bands, only 160 m and 17 m fall inside those ranges.

Hamlib's serial timing: a PTT command is about 25 characters and the radio echoes it. At 4,800 baud that is about 52 ms each way.
That is arithmetic, not a measurement. No report of Hamlib driving a real IC-M802 was looked for.

The brochure's continuous-transmission claim is for the radio. The tuners in [HF radio](../hf-radio/README.md) are rated 100 W continuous.

## How earlier modes got in

Seen only as search extracts of winlink.org pages, not opened:

- ARDOP: announced 2015-06-13 as a project of the foundation behind Winlink and one of its team, KN6KB.
- VARA: a notice that ARDOP and VARA were "fully integrated" for beta testing. Undated; a sysop's figures place it in early 2018.
- WINMOR: retired by the Winlink team in July 2020, so an accepted mode can also be removed.

## Not covered

- The Winlink acceptance standard, the sysop guidelines and the foundation's December testing post were not read first-hand.
- §97.309(a)(4) requires a publicly documented technique. ARDOP, Data2G and open-hf-2800 publish theirs. VARA's documentation was not checked.
- Interference between a 60 W transmission and a Pi: no figure found.
- Prices of sound interfaces and radios.
