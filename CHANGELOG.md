# Changelog

## 0.1.0 (unreleased)

Scaffold. Nothing draws a P&ID yet; this release sets up the pieces the later milestones build on. See `docs/PLAN.md`.

- Symbol library: the 52 CC0 symbols from the PFD generator (local `main`, 79ae93a), with the same file contract, so new symbols can flow back.
- Drawing engine: `pidgen.draw` (the PFD generator's `pid_lib.py`), `pidgen.symbols`, `pidgen.check_layout` and `pidgen.contact_sheet`, now importable as one package.
- ISA-5.1 tag parser `pidgen.isa`, ported from pid-to-kg with its letter tables inlined.
- DEXPI 2.0.1 writer and two-layer validator (XSD and metamodel) from pid-to-kg, with the DEXPI model files (CC BY 4.0).
- P&ID model (`pidgen.model`): equipment with nozzles, lines with ordered in-line and side items, instruments, loops, interlocks and sheets, as validated JSON. `python -m pidgen.model --schema` prints its JSON Schema.
- Standard profile `isa-ansi-d` (`pidgen.profile`): line number format and parsing, service codes, generic piping classes, insulation codes, hazard list and design policy.
- Engineering practices rulebook (`references/practices/`): 59 rules in 10 topics, each with its reason, exceptions and governing standard. Topics: isolation and DBB, valve selection, control valve stations, steam and condensate, pumps, relief, vents and drains, instruments, lines and utility connections.
- `pidgen.check_model`: 36 of those rules checked automatically, plus model consistency. A recorded `basis` overrides a rule for one item, and `--basis` prints the assumptions register.
- Example model `examples/tk101/model.json`: a heated hold tank with spared pumps, a level-control station, steam cascade, trap station, nitrogen blanket with DBB and an SIS feed trip.
- 42 new symbols (94 in all), drawn from scratch to the same file contract:
  - sheet elements: process, utility and signal off-page connectors, tie-in and battery limit
  - valve bodies: needle, angle, knife-gate and pinch
  - valves: lift check, stop-check, integral DBB, PVRV and vacuum breaker
  - a positioner
  - fittings: spec break, blind flange, cap, plug, flange pair, union, hose connection, basket and temporary strainers, sight glass, drain funnel, gooseneck vent, flame arrester, expansion joint, flexible hose and sample point
  - instruments: SIS balloon, interlock, auxiliary-panel balloon, orifice plate, magnetic, coriolis and vortex flowmeters, gauge glass, displacer, radar and diaphragm seal
- `pidgen.symbol_map`: maps every model item kind and type, instrument location and sheet element to its symbol. `check_model` reports item types that have no symbol.
- Tests for tag parsing, the symbol library, the drawing engine and the layout checker, DEXPI validation, profiles, the model, practices-to-checks agreement and one seeded design error per rule, run in CI.
