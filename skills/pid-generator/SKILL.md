---
name: pid-generator
description: Under development, not yet usable for drawings. Will generate multi-sheet P&IDs (piping and instrumentation diagrams) as SVG, with paired off-page connectors, line numbers, ISA-5.1 instrumentation, line and instrument lists and a validated DEXPI 2.0.1 file, from a process description or a PFD. Use only when the user is developing this skill or asks to check a P&ID model against engineering practice.
---

# P&ID Generator (in development)

This skill is at milestone 3 of 9. It can **design and check** a P&ID model, but it cannot draw one yet. For a conceptual drawing today, use the PFD generator.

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
3. **Record judgment.** Whenever you choose something a reviewer could question, add a `basis` with the reason. That includes departing from a practice rule (name the rule), choosing a fail position, or leaving out a bypass. Don't silence a rule without a real engineering reason.
4. **Check.** Run this, and fix every error:
   ```
   python -m pidgen.check_model model.json --basis
   ```
   Each finding names a rule ID, so look the rule up before changing the model. Then go through the `review` rules for the topics involved yourself, because code cannot check those.
5. **Report.** Report the assumptions register and the holds alongside the model.

`examples/tk101/model.json` is a complete, clean example. It shows a pump set, a control valve station, a steam trap station, relief, DBB on a utility connection and an SIS trip.

## What is here

- `references/practices/`: the engineering practices rulebook (59 rules, 36 checked automatically).
- `scripts/pidgen/model.py`, `profile.py`, `rules/`, `check_model.py`: the model, the standard profile and the checks.
- `assets/symbols/`: 94 symbols (CC0). That is the PFD generator's 52 plus 42 for P&ID detail: off-page connectors, battery limits, spec breaks, needle, knife-gate, pinch and angle bodies, check variants, integral DBB, PVRV, blinds, caps, plugs, strainers, flowmeters and level instruments. See `references/symbol-index.md` and `examples/symbol-library.png`.
- `scripts/pidgen/symbol_map.py`: which symbol draws each model item. A type with no symbol is a model finding.
- `scripts/pidgen/draw.py`, `symbols.py`, `check_layout.py`: SVG drawing primitives, the symbol loader and the layout checker.
- `scripts/pidgen/isa.py`: the ISA-5.1 tag parser.
- `scripts/pidgen/dexpi/`: the DEXPI 2.0.1 writer and validator.

Limits: the checks enforce good practice. They are not a HAZOP, a relief study or a company standard. The output is conceptual and not issued for construction.
