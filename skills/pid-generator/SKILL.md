---
name: pid-generator
description: Under development. Draws single-sheet P&IDs today; will generate multi-sheet P&IDs (piping and instrumentation diagrams) as SVG, with paired off-page connectors, line numbers, ISA-5.1 instrumentation, line and instrument lists and a validated DEXPI 2.0.1 file, from a process description or a PFD. Use only when the user is developing this skill or asks to check a P&ID model against engineering practice.
---

# P&ID Generator (in development)

This skill is at milestone 5 of 9. It can **design, check and draw** a single-sheet P&ID, using templates for the arrangements P&IDs repeat. Multi-sheet sets with off-page connector pairs, DEXPI export and the line and instrument lists come in later milestones.

The design and milestones are in `docs/PLAN.md` at the repository root.

## Designing a P&ID model

The model (`model.json`) is the single source of truth. The sheets, the lists and the DEXPI file will all be generated from it. Read `scripts/pidgen/model.py` for the fields, or print the JSON Schema:

```
python -m pidgen.model --schema
```

Work in this order:

1. **Read the practices first.** Read `references/practices/README.md`, then every topic file that applies to the process. They are the design rulebook: when a P&ID needs a component, and why. Apply them from first principles. Don't just pattern-match. Know what fails, leaks or hurts someone without each component.
2. **Write the model.**
   - Give every fluid its phase and hazards.
   - Give every equipment item its nozzles, contents and relief path.
   - Give every line its size, service, piping class and ordered items, from the profile's codes (`assets/profiles/isa-ansi-d.json`).
   - **Use a template wherever one fits** (`references/templates.md`): `cv_station`, `pump_set`, `psv_station`, `trap_station`, `orifice_run`, `battery_limit`, `dbb`, `utility_connection`, `sample_point`, `vessel_basics`, `level_bridle`, `utility_station`. A template call is one line in the model and expands to the complete arrangement. `python -m pidgen expand --list` shows the options; `python -m pidgen expand model.json` shows the result.
3. **Record judgment.** Whenever you choose something a reviewer could question, add a `basis` with the reason. That includes departing from a practice rule (name the rule), choosing a fail position, or leaving out a bypass. Don't silence a rule without a real engineering reason.
4. **Elaborate, then check.** Run:
   ```
   python -m pidgen elaborate model.json -o model.json
   python -m pidgen check model.json --basis
   ```
   `elaborate` makes the changes that have one obvious answer (a missing drain, root valve, strainer, PI, bleed, CSO mark, eccentric reducer, battery-limit blind) and marks each one as an assumption in the register. It never decides judgment calls such as a fail position or whether a vessel needs relief; it lists those. Decide each, then fix the model or record a `basis`.
   Each finding names a rule ID, so look the rule up before changing the model. Then go through the `review` rules for the topics involved yourself, because code cannot check those.
5. **Lay it out.** Give each equipment item a sheet position (`at`, or a zone `slot`) and each nozzle a face (`side`, `pos`). Give each line that starts or ends off the sheet a `layout.start` or `layout.end`. Leave everything else to the builder. Sheet units are 100 to the inch; the drawing area of an ANSI D sheet is about x 80-2700, y 340-2120.
6. **Build and review.** Each build is one round of review:
   ```
   python -m pidgen build model.json -o out/
   ```
   It draws every sheet, then runs `check_model`, `check_drawing` (the drawing says what the model says) and `check_layout` (nothing overlaps, crosses or dangles). It renders the sheet and cuts it into close-ups, and writes `out/review.md` with every finding and the zone it is in. Fix each finding, then look at the sheet and every close-up against `references/review-checklist.md`, which also says which layout hint fixes which problem. Fix in the model or its hints, never in the SVG, and build again.
   Stop after four rounds. Put anything still open in the model's `holds`, so it is printed on the sheet.
7. **Report.** Report the sheet, the assumptions register and the holds.

`examples/tk101/model.json` is a complete, clean example, and `examples/tk101/out/` is its build: the sheet, its render and its review. It is written with templates: a pump set, two control valve stations, an orifice run, a steam trap station, a PSV station, battery limits, DBB on a utility connection, vessel vents and drains, and an SIS trip.

## What is here

- `references/practices/`: the engineering practices rulebook (59 rules, 36 checked automatically).
- `scripts/pidgen/model.py`, `profile.py`, `rules/`, `check_model.py`: the model, the standard profile and the checks.
- `scripts/pidgen/templates.py`, `references/templates.md`: the templates. `scripts/pidgen/elaborate.py`: the mechanical fixes.
- `assets/symbols/`: 94 symbols (CC0). That is the PFD generator's 52 plus 42 for P&ID detail: off-page connectors, battery limits, spec breaks, needle, knife-gate, pinch and angle bodies, check variants, integral DBB, PVRV, blinds, caps, plugs, strainers, flowmeters and level instruments. See `references/symbol-index.md` and `examples/symbol-library.png`.
- `scripts/pidgen/symbol_map.py`: which symbol draws each model item. A type with no symbol is a model finding.
- `scripts/pidgen/sheet.py`, `furniture.py`: the sheet builder (equipment, nozzles, routes, items spaced along lines, balloons, signals, line numbers, line hops) and the sheet furniture (zoned border, title block, revisions, notes and holds, equipment description strip).
- `scripts/pidgen/check_drawing.py`: drawing against model, codes DRW-01 to DRW-10.
- `scripts/pidgen/cli.py`: `python -m pidgen build` (one review round), `check`, `elaborate` and `expand`.
- `references/review-checklist.md`: what code checks, what only eyes check, and which hint fixes what.
- `scripts/pidgen/draw.py`, `symbols.py`, `check_layout.py`: SVG drawing primitives, the symbol loader and the layout checker.
- `scripts/pidgen/isa.py`: the ISA-5.1 tag parser.
- `scripts/pidgen/dexpi/`: the DEXPI 2.0.1 writer and validator.

Limits: the checks enforce good practice. They are not a HAZOP, a relief study or a company standard. The output is conceptual and not issued for construction.
