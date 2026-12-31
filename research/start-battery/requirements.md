# Start battery: purpose and requirements

What the plugin is for and what it must do, from the owner's side. This is current
thinking, not a finished specification. How it does it is in
[plugin.md](plugin.md); what others have built is in [prior-art.md](prior-art.md).

## Purpose

You find out a start battery is failing when the engine won't start, and that can be
the worst possible moment. Every start is already a test of the battery. Recording
it lets the boat say, before you shut the engine down, whether to expect another
start.

This wording is a draft for the owner to rewrite. The plugin will live in its own
repository, `crankenstein`.

## Principles

1. **Measure first, then store, then derive, then show.** Each layer uses only the
   one before it, and the design is agreed in that order.
2. **Measurements are first-class.** Cranking voltage and current are shown for their
   own sake, not hidden behind a score.
3. **Prefer measures people already know,** with their usual names and units. A new
   one needs a reason.
4. **Objective numbers first, judgement second.** Indicators lead to judgements and
   planning; they don't replace them.
5. **A sound data model matters more than disk space.**
6. **It works on other boats.** No assumed names, engine count or sensor.
7. **Quiet, and well timed.** A warning is worth having while you can still act on
   it. There are alarms enough once the engine won't start.
8. **It informs and never blocks.** Someone on a lee shore may choose to use the last
   of the battery.

## Requirements

| # | Requirement | From principle |
|---|---|---|
| 1 | Every start attempt is kept, failed ones included, and survives a restart | 1, 5 |
| 2 | Any derived figure can be recalculated from what was stored | 1 |
| 3 | Every published number has a Signal K unit. `ratio` is used only for a comparison with a reference | 3 |
| 4 | Internal resistance is published in ohms and shown in milliohms | 3 |
| 5 | Resistance is compared with two baselines, shown side by side: this battery's early starts, and its rating | 4 |
| 6 | The rating is optional. CCA and MCA are separate inputs, because they are defined at different temperatures | 3, 6 |
| 7 | State of function is the predicted lowest voltage on the next start, with a yes or no against a limit | 3, 4 |
| 8 | It says when repeated tries are nearing the point where more will do no good | 7, 8 |
| 9 | It warns before shutdown, or while the battery drains at rest, if the next start is in doubt | 7 |
| 10 | Schema paths keep their schema meaning; a figure that means something else gets its own path | 3, 6 |
| 11 | A new path is on by default when it costs little and helps much; its name is a setting, and what turning it off loses is written down | 6 |
| 12 | Every figure from a past start shows how old it is, since a long gap between starts makes it less sure | 4 |
| 13 | Voltage and current are sampled continuously into a rolling window, so each record holds the zero before the start, the inrush and the release | 1, 2 |
| 14 | Inrush current and the dip it causes are shown for their own sake, whether or not a calculation uses them | 2 |

## This boat

- The start battery is AGM.
- There is no solar.
- A shunt is on hand; its rating, and how it reaches the HALMET, are open. See
  [symphony#254](https://github.com/mark-brannan/symphony/pull/254).

## Open

| Question | Who or what answers it |
|---|---|
| Is the start battery ever left on a shore charger? If so it may never rest, and the resting-voltage method needs an alternative | owner |
| What voltage is "won't start" for this engine? | recorded starts; a guess until then |
| Which way of working out resistance is best? See [plugin.md](plugin.md#how-samples-become-one-number) | car recordings favour the slope; a diesel recording, perhaps from a truck, would confirm it |
| How long may this engine be cranked without firing, given a wet exhaust and the starter's own limit? | the engine manual |
| Is the inrush used in any calculation, or only recorded and shown? | open |
| Should the start battery get its own temperature sensor? Coolant is a poor stand-in | owner, with the HALMET design |
| How is lost capacity caught, when a battery still cranks well? | open; the most common way AGM starter batteries failed in one study |
| Can resistance improve a capacity estimate, so `stateOfHealth` could be published honestly? | later; needs a measured capacity to check against |
| Look up CCA from a battery model name? | later; someone has to maintain the list |
