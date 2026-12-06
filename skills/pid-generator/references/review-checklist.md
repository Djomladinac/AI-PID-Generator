# Drawing review checklist

Every `pidgen build` is one round of review. Read `out/review.md`, fix what it
reports, then look at the rendered sheet and its close-ups against the visual
checklist below. Fix everything in the model or its layout hints, never in the
SVG, and build again.

Stop after four rounds. Anything still open becomes a numbered HOLD in the
model's `holds`, so it is printed on the sheet and listed in the delivery. A
problem left in the drawing must never be dropped silently.

## 1. What code checks

`review.md` has one section per check. Each finding names the zone it is in.

| Check | What it catches | Fix it in |
|---|---|---|
| `check_model` | Engineering practice rules (`references/practices/`) | the model: equipment, lines, items, or a `basis` |
| Builder | Things the sheet builder could not place well: a line too short for its items, a missing layout hint, a signal that cannot avoid a balloon | layout hints |
| `check_drawing` | The drawing does not say what the model says (codes below) | usually a layout hint; a model error if the model is wrong |
| `check_layout` | Overlaps, labels on lines, dangling ends, overshooting signals | layout hints |

### check_drawing codes

| Code | The drawing... |
|---|---|
| DRW-01 | lacks an equipment item, its tag, or its entry in the description strip |
| DRW-02 | lacks a line, or the line does not start and end on the nozzle, tee or connector the model names |
| DRW-03 | lacks an item on a line, or draws it as a different kind or with a different tag |
| DRW-04 | puts an item off its own line, or out of the model's order along it |
| DRW-05 | has no line number on a line, or the wrong one |
| DRW-06 | lacks an instrument balloon |
| DRW-07 | lacks a signal in a control loop |
| DRW-08 | lacks an interlock or one of its cause or effect signals |
| DRW-09 | lacks an item mounted on a nozzle (vent, drain, instrument tap) |
| DRW-10 | has the wrong drawing number in the title block |

## 2. What only eyes check

Look at the whole sheet first, then each close-up in `out/review/`.

**Reading the process**
- [ ] Can the main flow be followed left to right, or top to bottom, without
      backtracking?
- [ ] Does each line visibly leave and enter the right nozzle, with its arrow
      in the flow direction?
- [ ] Is every crossing a hop, and is no line hidden behind a symbol or a label?
- [ ] Is every off-page connector labelled with where the line comes from or
      goes to?

**Reading the details**
- [ ] Is each tag, line number and note next to the thing it names and nowhere
      else, so that it cannot be read as naming a neighbour?
- [ ] Are a valve's operator, tag and position (NC, CSO) all on the same side
      and clear of other text?
- [ ] Do control-valve stations, bypasses, bleeds and drains read as one
      assembly, with nothing else drawn inside them?
- [ ] Is every reducer next to its size change, labelled with both sizes?

**Reading the engineering**
- [ ] Does what is drawn look physically right as well as being topologically
      right? For example: an eccentric reducer drawn flat side up on a horizontal
      pump suction, a relief discharge that does not pocket, a steam trap below
      the equipment it drains.
- [ ] Do signals run from the measurement to the controller to the final
      element, with arrowheads on the device that receives them?

**The sheet**
- [ ] Do the title block, revision table, notes and holds match the model?
- [ ] Is anything outside the frame, or in the notes or title-block column?
- [ ] Would the drawing still read at half size? If text is lost at half
      size, there is too much on the sheet: move equipment apart or split the
      sheet.

## 3. Fixing

| You see | Change |
|---|---|
| Items crammed on a line, or a line too short | move the equipment apart (`at`), or add `layout.via` to lengthen the run |
| An item on the wrong run, or a station split by a corner | `layout.pin` the item, or a tee, at a distance along the line |
| Actuators or side items on the crowded side | `layout.flip` (`true`, `"vertical"` or `"horizontal"`) |
| A line number in a bad spot | `layout.pin.label` |
| Two lines parallel and too close | `layout.via` to move one onto its own corridor or band |
| A nozzle on the wrong face, or nozzles too close together | `Nozzle.side` and `Nozzle.pos`, or a larger `Equipment.box` |
| A signal crossing balloons | move the controller (`Instrument.at`) or the interlock (`Interlock.at`) |
| Anything the drawing gets right but the engineering gets wrong | the model, then `check_model` again |
