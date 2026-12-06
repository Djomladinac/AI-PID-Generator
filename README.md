# P&ID Generator

**A Claude skill that will turn a process description, or a PFD, into a multi-sheet P&ID set: editable SVG sheets with paired off-page connectors, the line list and instrument index, and a validated DEXPI 2.0.1 file.**

Status: in development (0.1.0, scaffold). It does not draw P&IDs yet. The full design is in [docs/PLAN.md](docs/PLAN.md).

It builds on two sibling projects:

- the [PFD generator](https://github.com/ScottDuncanAI/claude-manufacturing-skills), for the symbol library and drawing engine;
- pid-to-kg, for ISA tag parsing and the DEXPI 2.0.1 writer and validator. It will also read the generated drawings back as a round-trip test.

## Development

```
pip install -e ".[dev]"
pytest
python skills/pid-generator/scripts/pidgen/symbols.py --check
```

## License

MIT for the code. The symbols in `skills/pid-generator/assets/symbols/` are CC0 (see `PROVENANCE.md` there). The DEXPI model files in `skills/pid-generator/references/dexpi/2.0.1/` are © DEXPI Initiative, CC BY 4.0 (see `SOURCE.md` there).
