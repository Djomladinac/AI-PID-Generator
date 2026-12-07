# Plan: P&ID Generator skill

## Context

The PFD generator (`1. TOP PROJECTS/PFD Generator`) makes good conceptual PFDs. A P&ID is a step up: it must show everything that is in the field, including block valves, bleeders, vents and drains, reducers, control valve stations, relief paths, spec breaks, every instrument and its root valves, and interlocks. It also has to work across several sheets, with off-page connectors that name the right drawing.

The goal is a new Claude skill, `pid-generator`, in its own repo at `1. TOP PROJECTS/P&ID Generator`. It turns a process description, or a PFD from the PFD generator, into:
- a multi-sheet P&ID set as SVG
- a validated DEXPI 2.0.1 XML file
- the lists that come with a P&ID

Decisions already made:
- The skill gets its own standalone repo.
- The default standard is ISA-5.1 on ANSI D sheets.
- It accepts both inputs: a plain description, or PFD-generator output.

**Which version of the PFD generator to start from:** local `main`.
- It is 5 commits ahead of GitHub. Those commits hold the 52-symbol library, `symbols.py`, port-to-port routing and `check_layout.py`.
- GitHub's newer commits only rebrand the docs.
- So we copy from local `main`, and the PFD repo should be pushed separately.

## SVG is right, but it should not be the source of truth

SVG is right for the drawing: it is editable, diffable and text-searchable, it renders anywhere, and pid-to-kg can read it back. What changes is the source of truth.

In the PFD skill, the LLM writes a script that places everything by coordinates. That works for about 30 items on one sheet. A P&ID set has hundreds of items across sheets, and many facts have to agree everywhere:
- line numbers
- connector pairs
- tags across sheets
- the line list and instrument index

So the design puts a model first:

```
description / PFD  ──►  P&ID MODEL (JSON, validated)  ──►  SVG sheets (one per drawing)
                          (topology + data, no x/y)     ──►  DEXPI 2.0.1 XML (validated)
                                                        ──►  line list, instrument index, valve list,
                                                             equipment list, connector list (CSV/XLSX)
                                                        ──►  multi-page PDF set
```

- **The LLM does the engineering judgment.** It decides what equipment, valves, instruments, line classes and interlocks are needed, and writes the model.
- **Code does consistency.** It handles numbering, connector pairing, rendering, list generation, DEXPI mapping and checking.
- **DEXPI is a second view of the same model**, so the drawing and the DEXPI file can never disagree.

## What a complete P&ID must show (scope checklist)

This list is also the skill's elaboration checklist (`references/pid-content-checklist.md`). The LLM walks it item by item when turning a PFD-level description into a P&ID.

### 1. Equipment
- Tag, such as P-101A/B, E-201 or V-301.
- Equipment callout text: service name, size or capacity, design P and T, material, and insulation.
- Equipment description headers are placed along the top or bottom of each sheet, in ISA style.
- Nozzles are shown and identified (N1, N2, …) with size where known, plus manways shown symbolically.
- Spared equipment (A/B pumps) is drawn with both units.
- Drivers: motor (with HP), turbine or other.
- Packages and vendor scope are drawn as a dash-dot boundary with the note "BY VENDOR".
- Internals as needed: trays (with first and last tray numbers), demister, packing beds, baffles, weirs, vortex breakers, coils, jackets and agitators.

### 2. Piping
- **Line number on every segment**, in the format `size"-service-sequence-spec-insulation`, for example `3"-P-1001-A1A-IH`.
- The format is configurable in the standard profile.
- Line numbers change at branches, equipment and spec breaks.
- Flow arrows appear at sheet entries and exits, after junctions, and on long runs.
- **Spec breaks** are marked where the piping class changes, at the flange, with a symbol plus both class names.
- **Reducers and expanders** appear wherever size changes, such as at pump suction (eccentric, flat on top), at pump discharge, and at control valves. Size is shown on both sides.
- Insulation and tracing are coded in the line number. Traced lines get a tracer line.
- Jacketed pipe.
- Notes such as "SLOPE 1:100", "NO POCKETS", "FREE DRAINING", "MIN. LENGTH" and "GRAVITY FLOW".
- Line types:
  - major process
  - minor process
  - utility
  - existing
  - future
  - by vendor
  - underground
- Tie-in points (TP-01), battery limits, and utility connections such as N2, steam, CW, IA and PW, each with its header source.

### 3. Valves and manual components
- **Block and isolation valves** at every equipment nozzle connection that needs one, at instruments and at battery limits. Body types are gate, ball, butterfly, plug, globe, needle and knife gate.
- **Vents and drains:**
  - high-point vents and low-point drains on lines and equipment, with a valve plus a plug, cap or blind
  - drains to a closed system versus open drain hub or funnel
- **Bleeders and double block and bleed** for positive isolation, such as at analyzer, fuel gas and hazardous services.
- **Control valve stations:**
  - control valve with actuator, fail position (FO/FC/FL/FAI) and size
  - upstream and downstream block valves
  - bypass with a globe valve
  - drain or bleed between blocks
  - reducers, for example `2"x3"`
  - all as a configurable template, for example "full station", "blocks only" or "none"
- **Check valves:** at pump discharges, and where backflow from a higher-pressure system is possible.
- **Relief:**
  - PSV or PRV with tag, set pressure and size, for example `1"x2"`
  - inlet and outlet isolation marked CSO or LO
  - discharge to flare or atmosphere, with a "safe location" note
  - rupture disc ahead of the PSV with a PI or PSL telltale between them
  - thermal relief valves on blocked-in liquid lines
  - PVRV, breather or vacuum breaker on tanks, plus a flame arrester
- **Car seal and lock positions:** CSO, CSC, LO, LC and NC/NO valve status.
- **Blinds:** spectacle, spade and spacer, plus blind flanges.
- **Strainers:** permanent Y-type or basket, or temporary cone at pump suction.
- **Steam traps** with an upstream strainer and block valves and the condensate destination. **Sight glasses.** **Hose connections** with a utility station. **Sample connections**, with cooler and closed-loop detail when the fluid is hazardous.
- **Restriction orifices** (RO tag) and **minimum-flow recycle lines** on pumps.

### 4. Instrumentation (ISA-5.1-2024)
- Balloons by location:
  - field
  - main panel
  - auxiliary panel
  - DCS or shared display
  - PLC
  - **SIS** (diamond-in-square or the SIS-specific symbol)
- Every balloon carries the **full tag**, with letters per the ISA-5.1 letter table: first letter, modifiers and readout or output letters.
- Loop number and sheet-unique numbering follow the profile, for example `FT-1001`. The skill parses and validates the letters, reusing `isa.py` from pid-to-kg.
- **Primary elements**, with their taps and isolation:
  - flow: orifice plate with flanges and taps, venturi, magmeter, coriolis, vortex and ultrasonic
  - level: gauge glass with its two root valves and drain, displacer, radar, DP and float
  - pressure: gauge with root valve, diaphragm seal
  - temperature: thermowell
  - analyzer
- **Root and isolation valves** at every instrument process connection. **Transmitters** are shown separately from their elements where the reader needs that.
- **Signal line types** per ISA-5.1:
  - electric
  - pneumatic
  - hydraulic
  - capillary
  - data link (software)
  - mechanical link
  - guided EM
- **Control loops:** complete, with arrowheads. Cascade, ratio, split-range (with ranges noted), selector (`<`/`>`), feedforward.
- **Alarms:** H, HH, L and LL written beside the balloon, such as `LAHH`, or as separate balloons.
- **Interlocks and logic:** a diamond with a number (`I-101`), a reference to the cause-and-effect matrix, and trip actions shown at their final elements.
- **SIF tagging**, for example SIL 2 noted at the SIS balloon.
- **Valve accessories:** positioner, solenoid (XY), limit switches (ZSO/ZSC), handwheel, I/P converter, and on/off valves (XV).
- **Motor controls:**
  - HS start/stop (local and DCS)
  - run status (`YL` or `MS`)
  - VFD (`SC` or `SIC`)
  - interlock trips to the motor

### 5. Sheet furniture
- A border with **zone grid letters and numbers** (A–D × 1–8), so connectors can say "P&ID-102, zone C4".
- A **title block** with these fields:
  - company or project placeholders
  - drawing title
  - drawing number
  - sheet X of Y
  - revision
  - scale (NTS)
  - status (IFR, IFD or NOT FOR CONSTRUCTION)
  - drawn, checked and approved fields
  - date
- A **revision history table**.
- **Reference drawings list**: the legend sheet, the PFD and the other sheets in the set.
- **Notes and holds**: numbered general notes, and "HOLD" clouds for unresolved items.
- **Equipment description header strip.**
- **Legend sheet `P&ID-000`**, generated from the symbols, line types, abbreviations and tag letters that the set actually uses.

### 6. Multi-sheet and off-page connectors
- Each sheet has a drawing number. The set index is generated.
- **Off-page connectors** are pentagons or arrows pointing in the flow direction. Each one shows:
  - the line number
  - "TO" or "FROM" with the destination equipment or service
  - the **other drawing number** with its zone, for example `TO P&ID-102 (C4)`
- **Utility and instrument-signal connectors** use their own distinct style.
- **Connectors are generated by code, never written by hand.**
  - When a model connection spans two sheets, the code creates the mated pair.
  - The code assigns IDs.
  - It fills in each partner's drawing number and zone after layout.
- **Pairing checks:**
  - every connector has exactly one partner
  - the line number is the same on both sides
  - the flow direction is consistent (TO on one side, FROM on the other)
  - the zone is correct after layout

## Engineering practices: judgment the skill can show and defend

A P&ID is right only if every component is there for a sound engineering reason. The content checklist above says *what* a P&ID can show. The practices rulebook says *when* and *why*: when DBB is needed, which valve body suits which duty, where steam traps go, when a control valve gets a bypass. It has three layers:

1. **Practice documents** (`references/practices/*.md`), one per topic. Each rule has:
   - a stable ID (`CV-02`)
   - the rule
   - the first-principles reason
   - when it applies
   - exceptions
   - whether code checks it (`auto`) or a person does (`review`)
   - the governing standard, cited by number

   Claude reads them before designing. The engineer reviews and corrects them, which is how plant experience gets into the skill.
2. **Automated checks** (`pidgen/rules/checks.py`), one per `auto` rule, reporting under the rule's ID. `tests/test_practices.py` fails if the documents and the code disagree. `tests/test_check_model.py` seeds one design error per rule and confirms the check catches it.
3. **A recorded basis for every judgment call.** Any item, line or equipment can carry `basis: [{rule, reason}]`. A basis naming a rule silences that rule for that item, and every basis appears in the assumptions register (`check_model --basis`).

Company-specific choices are profile `policy` settings, not rules. Examples are the default control valve station, the bypass size limit and the DBB triggers.

## Architecture

### Repo layout (`1. TOP PROJECTS/P&ID Generator/`)
```
.claude-plugin/marketplace.json        # plugin "pid-generator"
.github/workflows/{tests.yml,package-skills.yml}
pyproject.toml  CHANGELOG.md  README.md  LICENSE (MIT)  .gitignore  .gitattributes
skills/pid-generator/
  SKILL.md
  assets/symbols/ … (PFD library copied + extended; same file contract; manifest.json)
  assets/profiles/isa-ansi-d.json      # line-number format, codes, piping classes, sheet, design policy
  assets/templates/                    # reusable sub-assemblies (see below)
  references/  pid-content-checklist.md  isa-5.1-letters.md  layout-rules.md
               multi-sheet-rules.md  symbol-index.md  dexpi/2.0.1/{Core,Plant,Builtin}.xml + XSD
  scripts/pidgen/
    model.py        # pydantic model (equipment, nozzles, lines, segments, inline items, instruments,
                    #   signals, loops, interlocks, connectors, sheets, notes, holds)
    profile.py      # loads the standard profile; tag & line-number formatting/parsing
    isa.py          # ISA tag parser/validator (port from pid-to-kg pidkg/isa.py)
    templates.py    # expand sub-assemblies into model components
    elaborate.py    # deterministic rule pass: adds what the checklist demands but the model lacks (suggestions, flagged)
    sheets.py       # sheet partitioning + off-page connector pair generation
    layout.py       # per-sheet placement: LLM-given equipment grid slots → auto-placement of inline items
    symbols.py      # copied from PFD (loader, ports, compose, flip, fit)
    draw.py         # SVG drawing primitives evolved from PFD pid_lib.py (route, jumps, bubble, tap, valves)
    furniture.py    # border+zones, title block, revision table, notes, equipment header strip, legend sheet
    render.py       # SVG→PNG/PDF (cairosvg → Chrome/Edge → svglib, from PFD pid_lib.render)
    lists.py        # line list, instrument index, valve list, equipment list, connector list
    dexpi/          # from pid-to-kg: writer.py, metamodel.py, validate.py + new map_model.py
    check_model.py  # engineering/topology rules (below)
    check_layout.py # PFD checker, extended (connectors, line-number labels, title block overlap)
    check_set.py    # cross-sheet: connector pairing, tag uniqueness, sheet refs, index consistency
    from_pfd.py     # import a PFD-generator build script/SVG into a starter model
    cli.py          # `pidgen build model.json -o out/`  → sheets, lists, DEXPI, PDF, check report
  examples/
tests/
```

### Templates: how the skill gets field-level detail right
Most P&ID detail is a small set of patterns that repeat. Each pattern is a template that expands into model components, and the LLM picks the template and its options instead of drawing each valve. Options are YAML parameters.

| Template | Expands to |
|---|---|
| `control_valve_station` | blocks ×2, bypass globe, bleed, reducers, CV with fail position, positioner |
| `pump_set` | A/B pumps, suction block + temp strainer + eccentric reducer, discharge concentric reducer + check + block, PG, casing drain/vent, min-flow line option, motor HS/run status |
| `psv_station` | inlet/outlet blocks CSO, PSV, optional RD + PI telltale, discharge header |
| `level_gauge_bridle` | standpipe, root valves, LG, LT, vent/drain |
| `orifice_run` | FE with flanges, taps, root valves, FT, optional straight-run note |
| `dbb_isolation` | block–bleed–block |
| `steam_trap_station` | blocks, strainer, trap, test valve, bypass option |
| `utility_station` | hose connections for N2/steam/water |
| `vessel_basics` | vent, drain, PSV nozzle, level instruments, manway |
| `sample_point` | root valve, optional cooler, return |

### Layout strategy
- **The LLM places only equipment**, into a coarse grid slot on each sheet, for example "column at slot C3".
- **Code lays out everything inline.** A line is an ordered sequence of inline items: valve, reducer, instrument tap, spec break. `layout.py` spaces them along the routed path at fixed pitch and reserves space for labels.
- **Templates come with pre-solved local geometry.** A control valve station is a known shape with a bounding box, so code moves it as one block.
- **Code places line-number labels** parallel to the run, in free space, using the label avoidance the PFD checker already has.
- **This changes the PFD model on purpose.** The PFD skill had the LLM write coordinates for everything. That does not scale to P&ID density, so here the LLM only says where equipment goes.
- **The verify-and-fix loop still exists.** Renders, zoom crops and checker findings feed back into slot and hint adjustments.

### Model checks (`check_model.py`), run before any drawing
- Every line segment has a size, service, number and spec, and both ends are connected.
- A class change has a spec break.
- A size change has a reducer.
- Every control valve has a fail position. A station policy is applied, or an exception is noted.
- Pumps:
  - every pump has a suction block, discharge check and discharge block
  - spared pumps are isolable
  - a centrifugal pump with a risk of low flow has a min-flow line or a note
- Every vessel or equipment item that can be blocked in has a relief path, unless a note says otherwise.
- No valve that can be closed sits between a PSV and its protected equipment, unless it is CSO or LO.
- Equipment has vents and drains. Lines have high-point vents and low-point drains where marked.
- Every instrument has a valid ISA tag, a unique number and a root valve. Every loop is complete from measurement to controller to final element.
- Every interlock has a cause, an effect and a number.
- Every utility connection has a source.
- Every off-page connector is paired.

## Symbol library additions

Start from the PFD's 52 symbols and keep the same file contract:
- `data-anchor-*` attributes
- `data-nozzle` groups
- the valve frame
- CC0 licence

That lets symbols flow back to the PFD skill. About 70 symbols are added in priority tiers.

**Tier 1, needed for the first example set (about 35):**

| Group | Symbols |
|---|---|
| Sheet | off-page connector (in/out, process vs utility vs signal), tie-in, battery-limit flag, spec-break, utility connection |
| Valve bodies | needle, angle globe, knife gate, pinch, 4-way, swing check, lift check, stop-check, integral DBB |
| Actuators and accessories | positioner, I/P, limit-switch pair, solenoid-on-actuator (composable) |
| Fittings | blind flange, cap, plug, flange pair, union, hose connection, Y-strainer, basket strainer, temp cone strainer, sight glass, drain funnel/hub, vent-to-atm, flame arrester, PVRV/breather, vacuum breaker, expansion joint, flexible hose, sample connection, insulation/tracing marks |
| Instruments | SIS balloon, interlock diamond, shared-display/DCS-with-light, orifice plate with flange taps, magmeter, coriolis, vortex, level gauge (glass), displacer, radar, diaphragm seal, analyzer balloon |

**Tier 2, broader equipment (about 35):**
- pumps: vertical, submersible, diaphragm, gear, screw, metering
- compressors and vacuum: reciprocating compressor, screw compressor, vacuum pump
- drivers: steam turbine, motor
- heat exchangers and towers: double-pipe, hairpin, cooling tower
- vessels and storage: knock-out drum with boot, dome-roof and floating-roof tanks, sphere
- solids handling: silo, bin, rotary valve, conveyor, bag filter, dryer
- other process equipment: scrubber, static mixer, eductor, desuperheater, silencer, venturi, ultrasonic, turbine meter, thermal mass

**Line styles, which are code, not symbols:**
- electric signal
- pneumatic `//`
- hydraulic
- capillary
- data link `o-o`
- mechanical link
- future
- existing
- by vendor
- traced
- jacketed

**Also:** `contact_sheet.py` and `symbols.py --check` are extended so every new symbol is proofed visually and its anchors checked.

## DEXPI
- Reuse pid-to-kg's DEXPI stack:
  - `P&ID to KG 2/skills/pid-to-kg/scripts/pidkg/dexpi/`: `writer.py` (the `Obj`, `to_xml` object model), `metamodel.py` and `validate.py` (checks against the XSD and the metamodel)
  - the bundled `references/dexpi/2.0.1/` files
- Write a new `map_model.py` that maps the P&ID model straight to DEXPI 2.0.1 Plant classes:
  - equipment, with nozzles
  - piping network systems, segments and items, with valves, reducers and spec breaks as piping components
  - instrumentation: process signal-generating functions, actuating functions and signal lines
  - off-page connectors, as piping network segment connectors with their references
  - loops
  - drawing and sheet metadata
- Export publishes the file only when both validations pass, the same rule pid-to-kg uses.
- DEXPI 2.0 is topology and data. The SVG stays the drawing.
- The shared DEXPI code is copied for now. A shared package can come later.

## Drawing review loop: the skill checks its own drawing and fixes it

After every build, the skill reviews what it drew. When a check fails, the fix goes into the model or the layout hints, and the set is regenerated. Nobody edits the SVG by hand, so the drawing and the model cannot drift apart. The checks run cheapest and most certain first:

1. **Model** (`check_model`): the design obeys the practices. This runs before drawing.
2. **Drawing against model** (`check_drawing`). Every drawn element carries `data-tag`, `data-line`, `data-item` and `data-sheet` attributes. The checker reads the SVG back and confirms these:
   - every model item appears exactly once
   - each item sits on the right line, in model order along the flow direction, and connects to the right nozzle or tee
   - every line shows its line-number label
   - every instrument shows its balloon, and every loop shows its signal lines
   - nothing is drawn that the model does not contain
3. **Layout** (`check_layout`): overlaps, crossings without jumps, label legibility and collisions, minimum font sizes, items outside the border, and dangling line ends.
4. **Sheet set** (`check_set`): connector pairs, the zones they reference, tags unique across sheets, the legend covering every symbol used, and the title-block and set index agreeing.
5. **Independent reader** (round trip): pid-to-kg reads the rendered PDF without seeing the model, and the result is compared with the model (see below).
6. **Visual review by Claude.** Claude inspects the rendered PNG and the zoom crops against a written checklist (`references/review-checklist.md`):
   - Could a field operator follow each line?
   - Is anything ambiguous, cramped or misleading?
   - Does each loop read correctly?

**Fixing:** Each finding names its cause, and the fix goes where the cause is:
- model content goes back to the model
- placement goes to the slot and layout hints
- a missing or misdrawn symbol goes to the library

The loop runs at most 4 rounds. Anything still unresolved is delivered as a HOLD in the assumptions and holds register, never silently. `pidgen build` writes `review.md`, listing each round's findings and fixes.

## Round-trip verification
This is the strongest test available because it uses Scott's own sibling tool:
1. Build the set: model → SVG sheets → PDF.
2. Run **pid-to-kg** on the PDF.
3. Compare the extracted knowledge graph with the source model on four things: equipment, line connectivity across sheets through the connectors, instruments with the variables they measure, and control loops.

If a machine can read the drawing back into the same topology, the drawing is unambiguous. The comparison also checks that the two DEXPI exports agree.

## SKILL.md workflow, as the skill will tell Claude
1. **Intake.** Take a description, or a PFD build script or SVG, which `from_pfd.py` turns into a starter model. Ask at most 3 questions:
   - the design pressure and temperature basis
   - the materials and piping classes, defaulting to a generic class table in the profile
   - the station and sparing policy
2. **Write the model.** Write `model.json`, with equipment, streams, instruments and loops, and use templates for the repeating patterns.
3. **Elaborate.** Walk the content checklist. Run `elaborate.py`, which adds suggestions and flags each one as an assumption. Then run `check_model.py` and fix every finding.
4. **Partition the sheets.** Usually one major equipment item or system per sheet. Assign each item to a sheet and an equipment grid slot.
5. **Build.** Run `pidgen build`. It produces the sheets, the legend sheet, the lists, DEXPI, the PDF and the check reports.
6. **Review and fix.** Run the drawing review loop (above): `check_drawing`, `check_layout`, `check_set`, the round trip, then a visual review of the zoom crops. Fix the model or the hints, rebuild, and repeat, up to 4 rounds. Report whatever is still open as a HOLD.
7. **Deliver:**
   - the set (SVGs plus PDF)
   - `model.json`
   - DEXPI
   - the lists
   - an assumptions and holds register
   - the standard caveat: conceptual, not issued for construction; no sizing, relief calculations or HAZOP

## Milestones
1. **Scaffold.**
   - Create the repo and copy `symbols.py`, the symbol library, the `pid_lib` routing and renderer, and `check_layout.py` from PFD local `main`.
   - Add pyproject, tests, CI, and a CHANGELOG at 0.1.0.
   - Port `isa.py` and the DEXPI stack from pid-to-kg.
2. **Model, practices and checks.** Build `model.py` (pydantic, JSON), `profile.py` (ISA, ANSI D, as JSON), the practices rulebook, `rules/` and `check_model.py` with seeded-error tests, and an example model (TK-101).
3. **Symbols, Tier 1.** Draw the Tier 1 symbols, then update the contact sheet and the anchor checks. Every symbol gets a `data-symbol` id so `check_drawing` can identify it.
4. **Single-sheet drawing.**
   - Build the furniture (border zones, title block, revision table, notes, header strip), inline layout and line-number labels.
   - Build `check_drawing` (drawing against model) and the review checklist; `pidgen build` runs the review loop.
   - The example is a TK-101 hold-tank P&ID, using the existing `tk-101-pfd` job as its PFD input.
   - *Done.* As built, the layout hints go a little beyond equipment slots. Claude also sets nozzle faces, the ends of off-sheet lines and, where the review asks for it, a band, corridor, pin or flip on a line. The builder does everything else. Each `pidgen build` is one review round; Claude drives the rounds, reading `review.md` and the close-ups.
5. **Templates.** Build the control valve station, pump set, PSV, level bridle, orifice run, DBB, steam trap and vessel basics templates, plus `elaborate.py`.
   - *Done.* Twelve templates, written in Python with options validated per template and company defaults read from the profile's `policy`, rather than as YAML files: an option that does not exist is an error, not silently ignored. `elaborate` fixes the findings that have one obvious answer, in the model as written, and lists the judgment calls. The TK-101 example is now written with templates and expands to the same arrangement.
6. **Multiple sheets.** Build `sheets.py`, connector pairing, zone back-fill, `check_set.py` and the legend sheet `P&ID-000`. The example is the C-201 depropanizer split across 3–4 sheets (column, overhead and reflux, reboiler and bottoms pumps), with connectors.
   - *Done.* The model is split into one view per sheet; a line between sheets is cut at its `sheet_break` and its two halves get a TO/FROM connector pair, and so does a loop or interlock signal. The build runs twice: the first pass records where each connector landed, the second prints each partner's drawing and zone. `check_set` codes SET-01 to SET-06. The legend sheet is generated from the symbols, line types, codes and letters the set uses. The C-201 example is three sheets plus the legend, with five line pairs and two signal pairs, and builds with no findings.
7. **Outputs.** Build DEXPI `map_model.py` with validation, the lists in CSV and XLSX, and the multi-page PDF.
   - *Done.* `map_model` maps straight from the model, using the sheet split so pipe and signal off-page connectors are paired as on the drawing; spec breaks start a new segment with the new piping class. Both examples export with no XSD or metamodel errors. The PDF is vector, printed by headless Chrome where Cairo is not installed. `pidgen build` makes all of it in the same round as the sheets.
8. **Inputs and checks.**
   - Build `from_pfd.py` and the round-trip test against pid-to-kg.
   - Tier 2 symbols.
   - Write the README in house style with the github-repo skill.
   - *Done, except a blind round trip.* README written in house style. `from_pfd` reads all three PFD-generator examples; the C-201 round trip through pid-to-kg scores 1.00 on tags and flow, 12/12 placement, 6/6 loops (`examples/c201/roundtrip/`); 32 Tier 2 symbols drawn and wired into the model and DEXPI.
9. **PFD-side follow-ups.** These are separate changes in the PFD repo:
   - Push its local `main`.
   - Narrow the PFD SKILL.md description so it no longer triggers on "P&ID".
   - Remove the `renames: pid-generator → pfd-generator` entry from its marketplace.json. It would hijack the new skill's name.
   - Fix the "50 symbols" text, which should say 52.
   - *Done as a pull request* (ScottDuncanAI/claude-manufacturing-skills#4): local `main` merged with GitHub's rebrand, the description narrowed, the rename entry already gone after the rebrand, 52 symbols in the text. Merging it is the owner's call.

## Verification
- `pytest`:
  - model validation
  - ISA tag parse round-trips
  - line-number formatting
  - template expansion snapshots
  - `check_model` catches seeded errors, such as a missing check valve, a blockable PSV inlet or an unpaired connector
  - `symbols.py --check`
- **The example builds run in CI.** `pidgen build examples/c201/model.json` must exit 0. The checks that must also pass:
  - `check_model`, `check_layout` and `check_set` find nothing
  - the DEXPI file passes both the XSD and the metamodel checks
- **Visual review:** look at the rendered PNG and PDF and the 3200 px zoom crops of every sheet.
- **Round trip:** pid-to-kg on the generated PDF gives the same equipment, connectivity (including cross-sheet connectors), instruments and loops as `model.json`.
- **Hand review:** compare the example against the content checklist, and confirm every off-page connector names the right drawing and zone.
