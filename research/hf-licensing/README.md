# HF licences: what each one lets the boat transmit

Marine HF voice is licensed today, at sea and at the dock. Amateur HF is not: no amateur licence turned
up under Solace's FCC registration number. General class is the one to get, and it gates every on-air test
of an amateur modem.

Rules are quoted from the [eCFR](https://www.ecfr.gov/current/title-47) as of 2026-12-18. Records are from
the FCC's [bulk licence files](https://data.fcc.gov/download/pub/uls/complete/) of 2026-12-20.

## What the FCC has on file

| | Ship station WDP8516 | Operator permit RR00232889 | Amateur |
|---|---|---|---|
| Status | Active | Active | None found |
| Held by | Solace's company, not Solace in person | Solace | |
| Granted | 2024-10-18 | 2024-10-18 | |
| Expires | 2034-10-18 | No expiry on the record | |
| Covers | VHF, HF, DSC; foreign voyages and foreign stations ticked | Operating the ship's radio | |

- **MF is not ticked.** The previous owner's licence (WDC6088, expired 2025-06-21) had it. MF is the 2 MHz
  band, with the 2182 kHz voice and 2187.5 kHz DSC distress frequencies. A station must not transmit "on
  frequencies or frequency bands not authorized on the current station license" (§80.89(f)).
- No EPIRB is ticked either; the previous owner's licence listed a 406 MHz one.
- Teleprinting (radiotelegraph) is not ticked. It "will not be authorized ... unless specifically requested"
  (§80.13(b)).
- The amateur search was by registration number. A licence under another number would not show.
- [The log](../../maintenance/log.md) has "obtained HF radio license" on 2024-07-31. Both grants are dated
  2024-10-18.

## The questions

**1. In port, at the dock, ashore.** Afloat at the dock is covered: nothing in §80.89 bars it, and a ship
station is one on a vessel "not permanently moored" (§80.5). On land is not: no transmitting "while on board
vessels located on land", except in drydock for repairs or aground in distress (§80.89(e)). Nothing in the
ship licence reaches a house or a bench. The one use from shore is a VHF handheld of 1 W beside the
waterway (§80.115). In a foreign port the host country's rules also apply.

**2. Which amateur class.** General. Technicians may send only Morse on 80, 40 and 15 m, and have data only
on 10 m (§97.301(e), §97.307(f)(9)). General has data on every HF band.

| Step | Figure | Source |
|---|---|---|
| Exams | Two, 35 questions each, 26 to pass | §97.501, §97.503 |
| Exam fee | $15 in 2026 and 2027, one try at each exam in one sitting | [ARRL VEC](https://www.arrl.org/arrl-vec-exam-fees) |
| FCC fee | $35, due within 10 days of the file number; upgrades free | [ARRL](https://www.arrl.org/fcc-application-fee) |
| Remote | Yes, by video | [ARRL](https://www.arrl.org/find-an-amateur-radio-license-exam-session), [HamStudy](https://hamstudy.org/sessions/remote) |
| Study time | 20 to 40 hours for both | Guess |
| General question pool | Titled 2023-2027, so a new one is likely mid-2027 | [NCVEC](https://ncvec.org/index.php/2023-2027-general-question-pool-release); the month is a guess |

**3. Which licence each data route needs.**

| Route | Licence | Holds today |
|---|---|---|
| Winlink on amateur bands, open-hf-2800 or any other modem | General; Technician reaches the 10 m gateways only | No |
| Marine email through a coast station. **Descoped, not to be investigated further**: see [decisions](../hf-data/decisions.md) | Ship station plus operator permit, and the coast station's consent | Licences yes |
| Receiving anything: weatherfax, time signals | None | Yes |

For the record on marine data: ship stations may send data to public coast stations as F1B, J2B or J2D
(§80.361(b)), and data outside the two old teleprinter standards may "utilize any modulation" within the
emission limits (§80.207(d), note 14). Whether the unticked teleprinting box matters for J2D data is not
settled by the text.

**4. What amateur messages may not carry.** Business in which the operator has a money interest, or for an
employer (§97.113(a)(3)); that includes the company that holds the ship licence. Messages "encoded for the
purpose of obscuring their meaning" (§97.113(a)(4)), so no encryption. Traffic that could regularly go by
another service (§97.113(a)(5)). Messages for other people only to countries with an agreement, emergencies
aside (§97.115). In distress, any means at all (§97.405).

**5. The IC-M802 on amateur bands: open.** An amateur station aboard "must be separate from and independent
of all other radio apparatus installed on the ship", except that a voluntary ship station may share its
antenna (§97.11(b)). Read plainly, one radio serving both services does not meet that. No FCC statement
either way was found. The reverse is clear: an amateur set may not be used on marine bands, because Part 80
transmitters must be certified for Part 80 (§80.203(a)).

**6. Testing into a dummy load.** No express permission or ban was found in Parts 2, 15, 80 or 97.

| Where | Standing |
|---|---|
| Aboard, afloat, on a licensed marine band | Covered by the ship licence and operator permit |
| At home, on an amateur band, with a General licence | Covered by the amateur licence |
| At home, with neither | Not covered by any licence; a shielded load radiates little, but no rule found says that is enough |
| Two sound cards, no transmitter | No licence needed |

Transmitter adjustments during installation or servicing that affect proper operation need a General
Radiotelephone licence holder in charge (§80.169(a)). The Restricted permit does not qualify.

## File these, in this order

1. **Amateur, Technician and General in one sitting.** $50. The FCC registration number already exists.
2. **Modify WDP8516 to add MF.** A "request for additional equipment" is a major change that needs approval
   first (§1.929(h), §1.947(a)). $35 (§1.1102); the FCC's fee guide says whether a regulatory fee is added.
   Add an EPIRB in the same filing if one is aboard.
3. **Ask the FCC about §97.11(b)** in writing, before choosing a radio for amateur use.

The operator permit needs nothing.

## Place, by licence, by band

"Now" means covered by what is held today.

| Place | Marine 2-3 MHz (MF) | Marine 4-25 MHz voice, DSC | Marine 4-25 MHz data | Amateur HF voice and data |
|---|---|---|---|---|
| At sea, US or international waters | After the MF change | **Now** | Now by licence; needs a coast station that accepts it | General, and §97.11 |
| At a US dock, afloat | After the MF change | **Now** | Same as at sea | General, and §97.11 |
| Foreign waters and ports | After the MF change, and host rules | **Now**, and host rules | Same, and host rules | General, and that country's permission |
| Hauled out | Drydock for repairs only, after the MF change | Drydock for repairs only | Drydock for repairs only | General, and §97.11 |
| At home or on a bench, with an antenna | No | No | No | General |
| At home or on a bench, dummy load | Not covered | Not covered | Not covered | General |
| Anywhere, receiving | Free | Free | Free | Free |
| Aboard, in distress | Any means | Any means | Any means | Any means |
