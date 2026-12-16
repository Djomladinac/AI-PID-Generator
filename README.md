# AI P&ID Generator

By Scott Duncan. Reach me on [LinkedIn](https://www.linkedin.com/in/scottduncanai/) or at [scottduncanai.com](https://scottduncanai.com/).

**Describe your process in plain English and get a multi-sheet P&ID set that shows what is in the field, with the reason behind every judgment call written down.**

[![P&ID-502 showing the D-502 deaerator and P-502A/B boiler feedwater pumps](skills/pid-generator/examples/b503/out/PID-502.png)](skills/pid-generator/examples/b503/out/PID-502.svg)

*D-502 deaerator and boiler feedwater pumps. Follow the pressure-controlled steam supply to N4 on the deaerating head. The [boiler example](example%20outputs/b503/out/) includes all eight process sheets, the legend, the PDF set, the lists and the review. [Browse all four example sets](example%20outputs/).*

`pid-generator` is a [Claude skill](https://code.claude.com/docs/en/skills) that designs and draws P&IDs (piping and instrumentation diagrams). It:

- **Draws the detail a P&ID carries:** block valves, vents and drains, reducers, control valve stations with blocks and bypass, check valves, relief valves with car-sealed isolation, spectacle blinds, steam trap stations, and every instrument with its root valve.
- **Designs the control and safeguards:** a control loop for every level, pressure and flow the process needs, each with its transmitter, controller and control valve, ISA-5.1 tags and balloons that show where the controller lives (field, DCS, PLC or safety system), signal lines from measurement to final element, the fail position of every valve, alarms, and trips and interlocks kept separate from the control they back up.
- **Applies a written rulebook:** 101 rules of piping, instrumentation and process design practice, each with the reason behind it. Examples are when to use double block and bleed, which valve body suits which duty, where a steam trap goes, and how a burner's fuel and air are cross-limited. 53 of them are checked automatically.
- **Records its judgment:** every fail position, omitted bypass or departure from a rule carries a written reason, collected into an assumptions register for the design review.
- **Splits a plant across sheets:** off-page connectors are made in matched pairs, and each names the partner drawing and grid zone ("TO P&ID-102 (C4)"). A check confirms both halves agree.
- **Produces the lists with the drawings:** the equipment list, line list, instrument index, valve list and connector list. A validated DEXPI 2.0.1 file comes from the same model, so a tag cannot be in one and missing from another.

It answers requests like "make a P&ID for a cooling tower with two circulating pumps and a chemical treatment skid", "draw the P&ID for the reflux system, with the pumps on their own sheet" and "check this design for missing isolation and relief". It can also start from a PFD drawn by the PFD generator.

**It builds on two other projects.** It starts from the symbol library and drawing code of the [PFD generator](https://github.com/ScottDuncanAI/claude-manufacturing-skills) and can read its PFDs in as a starting point. It uses the DEXPI writer and ISA tag reader from [P&ID to Knowledge Graph](https://github.com/ScottDuncanAI/PID-to-Knowledge-Graph), which also served as the independent reader for the round-trip test below.

## Quick start

No programming is needed. You need [Claude Code](https://code.claude.com/docs/en/overview) (the desktop app or the terminal version) and [Python](https://www.python.org/downloads/) 3.10 or newer (3.12 is the best choice; on Windows, tick **Add python.exe to PATH** when installing).

**1. Download it.** On this page, click the green **Code** button, then **Download ZIP**. Unzip the file somewhere you keep your work, such as `Documents`.

**2. Open the folder in Claude Code.** In the desktop app, start a new **Code** session and choose the unzipped folder (`AI-PID-Generator-main`). In the terminal version, open a terminal in that folder and type `claude`.

**3. Ask for a P&ID in plain words.** For example:

> Make a P&ID for a cooling tower with two circulating pumps, one duty and one spare, a side-stream filter and a chemical treatment skid.

> Make a P&ID for a water storage tank feeding two transfer pumps, with level control and a high-high level trip.

Claude reads the instructions in the folder by itself; there is no need to name the skill. The first time, it installs the Python packages it needs, and it asks your permission before running any command. It then asks up to three questions: the design pressure and temperature basis, the piping classes, and your sparing and control valve station policy. A one-sheet P&ID takes several minutes. A multi-sheet set takes longer, because Claude reviews every sheet and redraws until the checks are clean.

**4. Find the results.** Each job gets its own folder, `projects/<name>/`. The drawings and everything else are in its `out` folder.

Have a process description or a PFD already? Put the file (a Word file, a PDF, plain text, or a PFD generator `.svg`) in the folder and ask Claude to turn it into a P&ID. Add your plant's conventions if they differ from the defaults: piping classes, the line-number format, your control valve station standard.

**Want to see what it makes first?** Open the [`example outputs`](example%20outputs/) folder. Its four worked examples each have the model and the full set of outputs (PDF set, sheet images, lists, DEXPI file and review): [`tk101`](example%20outputs/tk101/out/), a heated hold tank on one sheet; [`c201`](example%20outputs/c201/out/), a depropanizer column on three sheets; [`b503`](example%20outputs/b503/out/), a steam boiler on eight sheets; and [`ct601`](example%20outputs/ct601/out/), a cooling tower with its water treatment and exchangers on three sheets. Start with the PDF in each `out` folder.

**5. Review the results.** Open `review.md` first: it lists every check result, every assumption and every hold. Then open the PDF set and check it against what you know of the process. Is every pump isolable? Does every relief valve have a path to a safe place? Do the off-page connectors land where they say? Ask follow-ups such as:

> Why is FV-202 fail-open?
>
> Add a sample point on the bottoms line and redraw P&ID-103.


**Use it from any folder (optional).** To have the skill load in every Claude Code session, not only in this folder, copy `skills/pid-generator` into your personal skills folder: `C:\Users\<your user name>\.claude\skills\` on Windows, `/Users/<your user name>/.claude/skills/` on macOS. The `.claude` folder is hidden: in File Explorer use **View → Show → Hidden items**, in Finder press **Cmd + Shift + .**.

## How it works

![How the skill works: your process description in plain language, or a PFD; 1 Claude designs it; 2 practice checks by tested scripts, with findings going back to Claude; 3 tested scripts draw the set; 4 Claude reviews it; your P&ID set](docs/how-it-works.svg)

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
- The drawing standard is ISA-5.1 on ANSI D sheets, with line numbers like `3"-PL-2030-A3A`. A second profile, `isa-a1-metric`, draws ISA-5.1 on ISO A1 sheets with an ISO 5457 zone grid and DN sizes (`DN80-PL-2030-A3A`); set `"profile": "isa-a1-metric"` in the model or pass `--profile isa-a1-metric`. The sheet, line-number format, service codes, piping classes and station policies are settings in one profile file.

See the worked examples in [`example outputs`](example%20outputs/): [`tk101`](example%20outputs/tk101/out/) (one sheet), [`c201`](example%20outputs/c201/out/) (a column on three sheets), [`b503`](example%20outputs/b503/out/) (a boiler on eight sheets) and [`ct601`](example%20outputs/ct601/out/) (a cooling water system on three sheets).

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

**This was not a blind test:** Claude read the sheets in the same session that wrote the model. The page readings, the answer key and the scores are in [`example outputs/c201/roundtrip/`](example%20outputs/c201/roundtrip/).

Both examples also build with no findings from the model checks, the drawing checks or the cross-sheet checks. CI rebuilds them on every change, and the test suite has 199 tests.

## Limitations

- **It designs a P&ID; it does not size anything.** Line sizes, relief valve set pressures and capacities, control valve sizes and pump duties come from you or are marked as placeholders and holds.
- **The rulebook is general practice, not your company's standard.** The defaults are common refinery and chemical plant practice. Thresholds such as when double block and bleed is required are settings, and should be set to your own standards before the drawings are relied on.
- **Layout is good, not drafting-room perfect.** Crowded sheets can take several review rounds, and Claude sometimes has to give placement hints. Expect to move the odd label by hand.
- **Reading a PFD works only for PFDs from the PFD generator.** It reads that tool's SVG files. A scanned or CAD PFD has to be described in words instead.
- **ISA-5.1 symbols only.** Two sheet standards: ANSI D with inch sizes, and A1 with DN sizes. ISO 10628 symbols and IEC 62424 instrument designations are not drawn.
- **The round-trip test above was not blind.** A reading by a session that has never seen the model is the stronger test and has not been done yet.

## Disclaimer

The P&IDs, lists and DEXPI files are conceptual design documents, marked NOT FOR CONSTRUCTION. They must be reviewed by a qualified engineer before they are used for design, procurement, construction, operations, management of change, or safety studies such as HAZOP or LOPA. The skill does no relief sizing, no hazard analysis and no SIL determination.

## Repository layout

```
CLAUDE.md                     tells Claude Code where the skill is and how to set it up
example outputs/              TK-101, C-201, B-503 and CT-601 with all outputs, the C-201 round trip, the symbol library sheet
projects/                     your P&ID jobs, one folder each (kept out of git)
skills/pid-generator/
  SKILL.md                    workflow Claude follows
  references/practices/       the design rulebook: 101 rules with their reasons
  references/                 content checklist, templates, review checklist, symbol index, DEXPI 2.0.1 model files
  assets/symbols/             131 symbols, each an SVG file with named connection points
  assets/profiles/            drawing standard settings: ISA-5.1 on ANSI D, ISA-5.1 on A1 (DN)
  scripts/pidgen/             model, rule checks, templates, sheet builder, checks, lists, PDF, DEXPI, PFD reader
  examples/                   the same examples as example outputs/, so they go with the skill when it is copied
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
