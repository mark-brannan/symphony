# How the two-wire masthead light picks its mode

The masthead light is an Asimow Mars 3: strobe, anchor and running light on two
wires. The question is what the two wires must carry for each mode. The circuit
that will drive it is in
[nav-light-controller.md](../../diagrams/electrical/nav-light-controller.md#the-masthead-is-one-power-channel-and-a-polarity-relay).

**Best guess, not tested on this light:** the mast is a third conductor. +12 V
on one wire gives one mode, +12 V on the other gives a second, and +12 V on both
gives a third.

| Aft wire | Forward wire | Mode (*guess*) |
|---|---|---|
| off | off | dark |
| +12 V | off | running or anchor |
| off | +12 V | the other of those two |
| +12 V | +12 V | strobe, possibly with the running light |

## Evidence

**A Mars 1 owner's thread**
([Cruisers Forum, 2014](https://www.cruisersforum.com/forums/f14/mast-head-lights-127438.html),
page 1 of 2, read from a saved copy). The Mars 1 is the same maker's light with
the same three functions; it may not be wired like the Mars 3.

| Post | Who | What it says |
|---|---|---|
| 1 | the owner | one brown and one yellow wire; three separate panel switches |
| 7 | had one "many years ago", from memory | "00 = all lights off", "01 = light "A" on (anchor light)", "10 = light "B" on (tri-color)", "11 = light "BC" on (tri-color and strobe)"; ground "might have been through the mast"; or "play with the polarity" |
| 9 | sells a different make | three functions on two wires work "if the negative is through the body of the light" |
| 13 | the owner, after using a voltmeter | "the wiring works on a +-,-+,++, current"; all three lights then worked |

**Post 13 needs a third conductor.** With + on both wires and no other path,
there is no voltage across the light and it stays dark.

**The dim anchor light fits too** (*guess*). The owner's anchor light was "very
dim" and the other two dead until the fixture was cleaned. A corroded return
through the mast would do that.

**Symphony's old relay** (the owner's photos, 2026-12-30; nothing metered). It
has three changeover poles and only one was wired. That pole appears to send one
feed to either the red or the black wire going out:

```text
              at rest ──── red wire ──┬── to the light
 feed ── pole                         └── indicator lamp ── shared return
              coil on ─── black wire ─┬── to the light
                                      └── indicator lamp ── shared return
```

Reversing a pair takes two poles. Two were spare and left unwired, which fits a
light that only needs + on one wire or the other.

**The [old hand notes](../../diagrams/electrical/nav-light-controller.md#old-hand-notes-on-the-mast-and-bow-lights)**
send both of the light's conductor pairs back toward the nav desk. Neither
lands on the strip's (−) terminal, so both may have been switched.

## The schemes compared

| Scheme | For | Against |
|---|---|---|
| **+ on either or both wires, return through the mast** | all three states in post 13; the single wired pole; no − on the strip | the notes label the light's terminals + and −; no mast bond has been checked |
| **Reversed polarity, no mast return** | the owner's memory; the + and − labels | gives only two modes; one pole cannot do it |
| **Reversed polarity, third mode by interrupting power** | needs only two wires | no source describes it |

The first scheme can also read as reversed polarity: a meter across the two
wires changes sign when + moves from one to the other.

## The test from the foot of the mast

No climb needed. Disconnect both of the light's
conductor pairs from the boat first: white and red at terminal 2, green and
black at their inline connectors. Use a 12 V battery with a 5 A fuse at its +.
Read the current at each step as well as watching the light.

**A light that comes on is proof; a dark one is not.** The bulbs are old and some
may be burned out, and a corroded joint looks the same from below.

| Step | Aft (white + red) | Forward (green + black) | Mast | Lights up if |
|---|---|---|---|---|
| 1 | + | − | open | the wires alone carry one mode |
| 2 | − | + | open | reversed polarity gives another |
| 3 | + | open | − | the mast is a return |
| 4 | open | + | − | the mast is a return |
| 5 | + | + | − | the third mode |

| Result | What it shows |
|---|---|
| Any lamp lit in 3 or 4, and that lamp dark or dim in 1 and 2 | the mast is the return, even if every other lamp is dead |
| A lamp bright in 1 or 2 | the two wires carry that mode without the mast |
| Dim in 1 or 2 | maybe two lamps in series, or a poor joint (*guess*) |
| Dark, no current | dead bulb, open joint or wrong hookup; cannot tell which |
| Everything dark, no current | nothing about the scheme; check the bulbs at the masthead |
| Fuse blows | a short between the conductors used in that step |

Only step 5 can show the third mode. If the strobe is dead it may add nothing to
the running light, so a plain result there does not rule the mode out.

An ohmmeter alone cannot settle it: a cold 18 W bulb reads about 1 Ω, close to a
dead short.

## What it means for the circuit

The drawn relay, K1, swaps the pair, so it can give +− and −+ but never + on
both. If the best guess holds, K1 cannot reach the third mode.

| Test shows | Circuit |
|---|---|
| the mast is the return | no relay: CH1 feeds one wire, CH2 the other, both on for the third mode |
| reversal without the mast | K1 as drawn |
| both work, or still unclear | two single-pole changeover relays, one per wire, each resting on − and moving its wire to +; CH2 works one, CH3 the other. This gives all four states |

A mast return needs the mast joined to the boat's negative. With two relays, CH1's bypass fuse alone lights
nothing: by hand it takes a second fuse, in CH2 or CH3.

**The mast need not stay the return.** The old hand notes show four conductors in
**The mast need not stay the return.** The old hand notes show four conductors in
the masthead cable, doubled into two pairs. A guess: splitting one pair would free
a conductor to carry the negative to the light's body. It needs a climb, and a
check that all four conductors are sound.
## What else is published

Read in search excerpts on 2026-12-30 and not confirmed against the pages. None
says how the modes are selected, and none names a Mars 3.

| Source | What it says |
|---|---|
| [Cruising World, Oct 1991, p. 179](http://books.google.com/books?id=XbgC4rXzHVYC) | "replace your current single-function masthead light with one of our three-function lights without any additional wiring" |
| [Cruising World, Apr 1991, p. 116](http://books.google.com/books?id=jJstEru2_6IC) | "Using modern switching techniques"; "running, anchor and strobe" |
| [Henderson, *Sailing at Night*, 1987, p. 10](http://books.google.com/books?id=vG-WVXGNvnUC) | the Mars-1 "combines a tricolor navigation light, an anchor light, and a strobe flasher" |
