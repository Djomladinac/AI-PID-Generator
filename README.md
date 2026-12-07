# P&ID Generator

By Scott Duncan. Reach me on [LinkedIn](https://www.linkedin.com/in/scottduncanai/) or at [scottduncanai.com](https://scottduncanai.com/).

**Turn a process description or a PFD into a multi-sheet P&ID set that shows what is in the field, with the reason behind every judgment call written down.**

`pid-generator` is a [Claude skill](https://code.claude.com/docs/en/skills) that designs and draws P&IDs (piping and instrumentation diagrams). It:

- **Shows what a PFD leaves out:** block valves, vents and drains, reducers, control valve stations with blocks and bypass, check valves, relief valves with car-sealed isolation, spectacle blinds, steam trap stations, and every instrument with its root valve.
- **Applies a written rulebook:** 59 rules of piping and instrumentation practice, each with the reason behind it. Examples are when to use double block and bleed, which valve body suits which duty, and where a steam trap goes. 36 of them are checked automatically.
- **Records its judgment:** every fail position, omitted bypass or departure from a rule carries a written reason, collected into an assumptions register for the design review.
- **Splits a plant across sheets:** off-page connectors are made in matched pairs, and each names the partner drawing and grid zone ("TO P&ID-102 (C4)"). A check confirms both halves agree.
- **Produces the lists with the drawings:** the equipment list, line list, instrument index, valve list and connector list. A validated DEXPI 2.0.1 file comes from the same model, so a tag cannot be in one and missing from another.

It answers requests like "turn this PFD into a P&ID", "draw the P&ID for the reflux system, with the pumps on their own sheet" and "check this design for missing isolation and relief".

**It builds on two other projects.** It starts from the symbol library and drawing code of the [PFD generator](https://github.com/ScottDuncanAI/claude-manufacturing-skills) and can read its PFDs in as a starting point. It uses the DEXPI writer and ISA tag reader from [P&ID to Knowledge Graph](https://github.com/ScottDuncanAI/PID-to-Knowledge-Graph), which also served as the independent reader for the round-trip test below.

## Quick start

No programming is needed. You need [Claude Code](https://code.claude.com/docs/en/overview) (the desktop app or the terminal version) and [Python](https://www.python.org/downloads/) 3.10 or newer (3.12 is the best choice).

**1. Download the skill.** On this page, click the green **Code** button, then **Download ZIP**. Unzip the file.

**2. Install it.** In the unzipped folder, open `skills` and copy the `pid-generator` folder into your personal Claude skills folder:

| System | Skills folder |
|---|---|
| Windows | `C:\Users\<your user name>\.claude\skills\` |
| macOS | `/Users/<your user name>/.claude/skills/` |

If the `skills` folder doesn't exist yet, create it. The `.claude` folder is hidden by default: in Windows File Explorer use **View → Show → Hidden items**, and in macOS Finder press **Cmd + Shift + .** to show it.

**3. Add your files.** Make a new folder for the project and put in it whichever of these you have:

- a process description: equipment, streams, design conditions, control scheme (a Word file, a PDF or plain text);
- a PFD drawn by the PFD generator (its `.svg` file);
- your plant's conventions, if they differ from the defaults: piping classes, the line-number format, your control valve station standard.

Open that folder in Claude Code: in the desktop app, start a new Code session and choose the folder.

No process at hand? The two worked examples in [`skills/pid-generator/examples/`](skills/pid-generator/examples/) each have a model and the full set of outputs. One is a heated hold tank on one sheet; the other is a depropanizer on three sheets plus a legend.

**4. Ask Claude to design the P&ID.** For example:

> Turn the PFD in this folder into a P&ID. Spared reflux pumps, full control valve stations, and put the reboiler and bottoms pumps on their own sheet.

The skill loads by itself; there is no need to name it. The first time, Claude installs the Python packages it needs, and it asks your permission before running commands. Claude asks up to three questions first: the design pressure and temperature basis, the piping classes, and your sparing and station policy. A one-sheet P&ID takes several minutes. A three-sheet set takes longer, because Claude reviews every sheet and redraws until the checks are clean.

**5. Review the results.** Open `review.md` first: it lists every check result, every assumption and every hold. Then open the PDF set and check it against what you know of the process. Is every pump isolable? Does every relief valve have a path to a safe place? Do the off-page connectors land where they say? Ask follow-ups such as:

> Why is FV-202 fail-open?
>
> Add a sample point on the bottoms line and redraw P&ID-103.

## How it works

![How the skill works: your process description or PFD; 1 Claude designs it; 2 practice checks by tested scripts, with findings going back to Claude; 3 tested scripts draw the set; 4 Claude reviews it; your P&ID set](docs/how-it-works.svg)

**Claude makes the engineering decisions; tested Python scripts keep everything consistent.** Choosing what a line needs takes judgment: whether this pump needs a minimum-flow line, or this control valve a bypass. Numbering, pairing connectors, laying out the sheets, writing the lists and checking the result are routine, and must come out the same every time.

The single source is a **plant model**: a structured text file (JSON) listing the equipment and its nozzles, every line with its items in flow order, the instruments, the loops and the interlocks. The sheets, the lists and the DEXPI file are all generated from it. A fix is made in the model, never in the drawing, and everything is regenerated.

### 1. Claude designs it

- Reads the practice rulebook first. Each rule (`PMP-02`, `CV-02`, `REL-03`, ...) gives a first-principles reason (what fails, leaks or hurts someone without the component), when the rule applies, its exceptions and the standard it comes from.
- Writes the model. The arrangements a P&ID repeats are **templates**: one line in the model expands to the whole arrangement. There are 12: control valve station, pump set, relief valve station, steam trap station, orifice run, battery limit, double block and bleed, utility connection, utility station, sample point, vessel vents and drains, and level bridle.
- Gives a written reason (a "basis") for every choice a reviewer could question.
- From a PFD, a script first reads the PFD drawing into a starter model: equipment, the two ends of every line, control valves with their fail positions, instruments and loops. Claude then adds the P&ID detail.

### 2. Practice checks

- The rule checks run on the model before anything is drawn. Routine items (a battery-limit block valve and blind, a temporary strainer, vessel vents and drains) are added automatically, and each one is marked as an assumption to confirm.
- The rest come back to Claude as findings that need a decision. Examples are a pump with no discharge check valve, a relief valve with a closable inlet valve that is not car-sealed open, a control valve station missing its bypass, and a thermowell missing on a temperature element.
- A finding is cleared by fixing the model, or by writing down why the rule does not apply here. A rule is never silenced without a reason.

### 3. Draw the set

| Step | What it does |
|---|---|
| Split | Assigns equipment to sheets and makes a matched pair of off-page connectors wherever a line or a control signal crosses sheets |
| Lay out | Places equipment where Claude asked, then spaces the valves and fittings along each line and places line numbers and instrument balloons |
| Sheet furniture | Border with zone grid, title block, revision table, equipment header strip, notes and holds. A legend sheet is drawn from the symbols the set actually uses |
| Check the drawing | Confirms every model item is drawn, in order, on the right line. Looks for overlaps, labels on lines and loose ends, and confirms each connector names the right drawing and zone |
| Outputs | Writes the PDF set, the lists and the DEXPI file. The DEXPI file is written only if it passes both the official schema and the DEXPI model check |

### 4. Claude reviews it

- Claude opens close-ups of every sheet and works through a checklist of things only eyes can judge. Could an operator follow this line? Is an eccentric reducer flat side up on a horizontal pump suction?
- Fixes go into the model or the layout hints, and the set is drawn again. After four rounds anything still open becomes a HOLD printed on the sheet, never something dropped without a word.

## Outputs

```
out/
  review.md            open this first: every check result, the assumptions register and the holds
  C-201-set.pdf        the whole set, one page per sheet at full size (ANSI D, 34 x 22 in)
  PID-000.svg          legend and drawing index (multi-sheet sets)
  PID-101.svg ...      one editable SVG per sheet, with a PNG beside each
  C-201.dexpi.xml      DEXPI 2.0.1, validated
  lists/
    lists.xlsx         all five lists in one workbook
    equipment-list.csv, line-list.csv, instrument-index.csv,
    valve-list.csv, connector-list.csv
model.json             the plant model everything above is drawn from
```

- **SVG** is an open drawing format. The sheets open in a web browser and can be edited in Inkscape or Illustrator, and every tag is real text you can search.
- **DEXPI** is the open exchange standard for P&ID data. The file carries the topology and data, not the graphics. Its report lists what DEXPI 2.0.1 has no place for here, such as valve positions, set pressures and insulation codes, so nothing is lost silently.
- The drawing standard is ISA-5.1 on ANSI D sheets, with line numbers like `3"-PL-2030-A3A`. The line-number format, service codes, piping classes and station policies are settings in one profile file.

See the worked examples: [`examples/c201/out/`](skills/pid-generator/examples/c201/out/) and [`examples/tk101/out/`](skills/pid-generator/examples/tk101/out/).

## Tested by reading the drawings back

The C-201 depropanizer example is a column with an overhead condenser, a reflux drum, spared reflux and bottoms pumps, a kettle reboiler on a temperature-to-steam cascade, and a minimum-flow line. It is drawn on three sheets with seven off-page connector pairs.

The PDF was read back into a knowledge graph with the [P&ID to Knowledge Graph](https://github.com/ScottDuncanAI/PID-to-Knowledge-Graph) skill, using only the PDF. The graph was then scored against the model:

| Measure | Result |
|---|---|
| Tags (equipment, instruments, control and relief valves, orifices) | 36 of 36, no extras |
| Equipment-to-equipment flow, including across sheets through the connectors | 12 of 12, no extras |
| Instrument placement (the equipment each sensor is on or nearest) | 12 of 12 |
| Control loops found | 6 of 6 |

Two loops, TIC-203 → FIC-202 and LIC-201 → LV-201, each lost one member. Both signals cross sheets, and the reader joins off-page connectors for pipes but not yet for signals. The drawing shows both through paired signal connectors.

**This was not a blind test:** Claude read the sheets in the same session that wrote the model. The page readings, the answer key and the scores are in [`examples/c201/roundtrip/`](skills/pid-generator/examples/c201/roundtrip/).

Both examples also build with no findings from the model checks, the drawing checks or the cross-sheet checks. CI rebuilds them on every change, and the test suite has 199 tests.

## Limitations

- **It designs a P&ID; it does not size anything.** Line sizes, relief valve set pressures and capacities, control valve sizes and pump duties come from you or are marked as placeholders and holds.
- **The rulebook is general practice, not your company's standard.** The defaults are common refinery and chemical plant practice. Thresholds such as when double block and bleed is required are settings, and should be set to your own standards before the drawings are relied on.
- **Layout is good, not drafting-room perfect.** Crowded sheets can take several review rounds, and Claude sometimes has to give placement hints. Expect to move the odd label by hand.
- **Reading a PFD works only for PFDs from the PFD generator.** It reads that tool's SVG files. A scanned or CAD PFD has to be described in words instead.
- **One drawing standard so far.** ISA-5.1 on ANSI D sheets. ISO 10628 symbols and A1 sheets would need a second profile.
- **The round-trip test above was not blind.** A reading by a session that has never seen the model is the stronger test and has not been done yet.

## Disclaimer

The P&IDs, lists and DEXPI files are conceptual design documents, marked NOT FOR CONSTRUCTION. They must be reviewed by a qualified engineer before they are used for design, procurement, construction, operations, management of change, or safety studies such as HAZOP or LOPA. The skill does no relief sizing, no hazard analysis and no SIL determination.

## Repository layout

```
skills/pid-generator/
  SKILL.md                    workflow Claude follows
  references/practices/       the design rulebook: 59 rules with their reasons
  references/                 content checklist, templates, review checklist, symbol index, DEXPI 2.0.1 model files
  assets/symbols/             126 symbols, each an SVG file with named connection points
  assets/profiles/            drawing standard settings: ISA-5.1, ANSI D
  scripts/pidgen/             model, rule checks, templates, sheet builder, checks, lists, PDF, DEXPI, PFD reader
  examples/                   TK-101 (one sheet) and C-201 (three sheets), with all outputs and the round trip
docs/                         README diagram, the script that draws it, and the design plan
tests/                        pytest suite: rules, templates, drawing, sets, outputs, PFD reading
```

## Development

```bash
pip install -e ".[dev]"
pytest
python skills/pid-generator/scripts/pidgen/symbols.py --check
```

`python -m pidgen build <model.json> -o <out>` (run from `skills/pid-generator/`) builds a set; the design plan is in [docs/PLAN.md](docs/PLAN.md).

## License

MIT. See [LICENSE](LICENSE). The symbols in `skills/pid-generator/assets/symbols/` are CC0 (see `PROVENANCE.md` there). The DEXPI model files in `skills/pid-generator/references/dexpi/2.0.1/` are © DEXPI Initiative, CC BY 4.0 (see `SOURCE.md` there).
