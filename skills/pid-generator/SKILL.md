---
name: pid-generator
description: Under development, not yet usable. Will generate multi-sheet P&IDs (piping and instrumentation diagrams) as SVG, with paired off-page connectors, line numbers, ISA-5.1 instrumentation, line and instrument lists and a validated DEXPI 2.0.1 file, from a process description or a PFD. Use only when the user is developing this skill.
---

# P&ID Generator (in development)

This skill is at milestone 1 of 9 (scaffold). It cannot draw a P&ID yet.
For a conceptual drawing today, use the PFD generator.

The design, scope checklist and milestones are in `docs/PLAN.md` at the
repository root.

What is here so far:

- `assets/symbols/`: the 52-symbol library from the PFD generator (CC0).
- `scripts/pidgen/draw.py`: SVG drawing primitives (`PID` class, port-to-port routing).
- `scripts/pidgen/symbols.py`: symbol loader; `python symbols.py --check` checks the library.
- `scripts/pidgen/check_layout.py`: layout checker for a drawn sheet.
- `scripts/pidgen/isa.py`: ISA-5.1 tag parser.
- `scripts/pidgen/dexpi/`: DEXPI 2.0.1 writer and validator; `references/dexpi/2.0.1/` holds the standard's files.
