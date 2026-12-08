# C-201 round trip: can the drawing be read back into the model?

The drawn set (`../out/C-201-set.pdf`) was read back into a knowledge graph with
the sibling **pid-to-kg** skill. Only the PDF was used: pages 2–4, the three
process sheets. The graph was then scored against `gold.json`, which
`pidgen gold` writes from `../model.json`.

| Measure | Result |
|---|---|
| Tags (equipment, instruments, control and relief valves, orifices) | precision 1.00, recall 1.00 (36 of 36) |
| Equipment-to-equipment flow, across sheets through the off-page connectors | precision 1.00, recall 1.00 (12 of 12) |
| Instrument placement (the equipment each sensor is on or nearest) | 12 of 12 |
| Control loops found | 6 of 6, mean member overlap 0.90 |

Both loops that are not exact cross sheets on a **signal**:

- **T-203**: TIC-203 on P&ID-101 resets FIC-202 on P&ID-102.
- **L-201**: LIC-201 on P&ID-101 moves LV-201 on P&ID-103.

The drawing shows both through paired signal connectors that name the tag and
the partner drawing (`TO P&ID-103 (B3)` / `FROM P&ID-101 (A7)`). pid-to-kg joins
off-page connectors for pipes but not yet for signals, so each loop loses its
far-side member. This is a reader limitation, not an ambiguity in the drawing.

## How it was run

```bash
python -m pidgen gold model.json -o roundtrip/gold.json
python <pid-to-kg>/scripts/probe_pdf.py out/C-201-set.pdf --work rt --pages 2-4
python <pid-to-kg>/scripts/render_pages.py rt
python <pid-to-kg>/scripts/make_hints.py rt
#   read each sheet into rt/extract/page_NN.json (pid-to-kg's extraction procedure)
python <pid-to-kg>/scripts/build_kg.py rt
python <pid-to-kg>/scripts/eval_kg.py rt/kg roundtrip/gold.json
```

`extract/` holds the three page readings, `score.txt` and `score.json` the
result, and `pid-to-kg-summary.md` the graph's own summary.

**Drawing version.** The readings were made before the overlap fixes of 0.1.0 (head nozzles, the bridle vent, tag positions). Those moved items on the sheets but changed no tag, line or connection.

**Caveat.** Claude read the sheets in the same session that wrote the model. The
reading followed the procedure and recorded only what the images show, but it is
not blind. A blind reading, by a separate session that has never seen the
model, is the stronger test and is the next step.

**Process design revision.** The drawing and `gold.json` now include the process design
changes: column pressure control (PIC-201, PV-201), kettle level control (LIC-204 in
place of LIC-201), the temperature cascade on the steam (TIC-207), low-low level and high
pressure trips (I-201 to I-203), the cooling water relief valve (PSV-202) and more column
instruments. The readings in `extract/` and the scores above are for the drawing before that
revision, and have not been redone; `gold.json` is regenerated so `pidgen gold` stays tested.
