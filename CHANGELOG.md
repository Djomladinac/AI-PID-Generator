# Changelog

## 0.1.0 (unreleased)

Scaffold. Nothing draws a P&ID yet; this release sets up the pieces the later milestones build on. See `docs/PLAN.md`.

- Symbol library: the 52 CC0 symbols from the PFD generator (local `main`, 79ae93a), with the same file contract, so new symbols can flow back.
- Drawing engine: `pidgen.draw` (the PFD generator's `pid_lib.py`), `pidgen.symbols`, `pidgen.check_layout` and `pidgen.contact_sheet`, now importable as one package.
- ISA-5.1 tag parser `pidgen.isa`, ported from pid-to-kg with its letter tables inlined.
- DEXPI 2.0.1 writer and two-layer validator (XSD and metamodel) from pid-to-kg, with the DEXPI model files (CC BY 4.0).
- Tests for tag parsing, the symbol library, the drawing engine and the layout checker, and DEXPI validation, run in CI.
