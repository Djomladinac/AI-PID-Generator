# Process design rulebook: draft structure for review

Status: **Implemented; this draft is kept for its reasoning.** The rulebook as built is in
`skills/pid-generator/references/practices/` (`process-system.md`, `traits.md`, `columns.md`,
`vessels.md`, `exchangers.md`) and `scripts/pidgen/families.py`. Rule IDs changed on the way:
the system rules are SYS-01 to SYS-07 and the trait rules TR-01 to TR-20, and where this draft
and the practice files differ, the practice files are right.

## Why this is needed

The current rulebook (59 rules) covers **piping and accessories**: isolation, valve selection, control
valve stations, relief paths, vents and drains, steam traps, pumps and line data. It has nothing on
**process design**: what each piece of equipment needs to be controlled, protected and operated.
That is why the C-201 example passes every check with zero findings and still has no column pressure
control, no low-level pump trips and no cooling-water thermal relief.

## How it is organised

Writing rules for each equipment type separately would mean hundreds of rules that mostly repeat each
other. Instead, rules attach to what equipment **does**, in three layers:

1. **System rules (SYS):** apply to the whole model, not to one item. Two of them, inventory control
   and the overpressure-cause walk, catch most process-design omissions on their own.
2. **Traits (TR):** a behaviour such as "holds a liquid level" or "has heat input". Each trait carries
   the rules for that behaviour. An equipment item gets every rule of every trait it has.
3. **Families (FAM) and variants:** each family declares its usual traits, then adds only the few rules
   unique to it. A variant, such as a kettle reboiler, changes or adds a handful of rules to its family.

Equipment with no family still gets the system and trait rules. The drawing also carries a visible flag:
"no family rules for this type, check by hand".

**How an item gets its traits.** The family gives the defaults. The model can add or remove a trait on
one item, with a `basis` recording why, exactly as rule exceptions work today. Some traits are derived
from the model rather than declared. For example, "feeds a pump" is true when a line runs from the item
to a pump suction, and "hazardous inventory" comes from the fluid's `hazards`.

**What the rules propose and what they decide.**
- A rule that has one clear answer adds the component, through `elaborate`, and records it as an
  assumption. A missing sample point is an example.
- A rule that needs judgment proposes the typical safeguard **as a hold**. Low-low level trips and
  emergency isolation valves are examples. The skill does not do HAZOP or LOPA, and must not pretend to
  set a safety integrity level.

### Columns in the tables below

- **Source:** the published practice each rule paraphrases, cited by number only. Nothing is copied.
- **Conf.:** how sure I am that the rule matches common industry practice. High means a widely held
  convention. Medium means common, but owner standards differ. Low means my best reading, to verify
  first.
- **Check:** `auto` means code can check it from the model. `review` means it needs eyes.

---

## 1. System rules

| ID | Rule (short) | What the P&ID must show | Source | Conf. | Check |
|---|---|---|---|---|---|
| SYS-01 | **Every inventory is controlled** | Every liquid holdup has its level controlled, and every gas or vapour space has its pressure controlled. An inventory that floats on a neighbour needs a `basis` saying which controller holds it. For example, a drum floats on the column pressure. | Plantwide control texts (Luyben, Skogestad); degrees-of-freedom analysis | High | auto |
| SYS-02 | **Every overpressure cause has a safeguard** | For each pressure-containing system, go through the API 521 list of causes: blocked outlet, control valve failure, cooling failure, reflux failure, power failure, instrument air failure, fire, tube rupture, abnormal heat input, check valve failure, thermal expansion, runaway reaction, and opening of a valve that should be closed. Record each cause as covered by the PSV, not credible (with a `basis`), or a hold. | API 521 | High | auto (that the list is complete), review (the answers) |
| SYS-03 | **Fail positions agree with each other** | On loss of air or power, the control valves together drive the unit to a safe state. For example, steam closes, cooling opens and feed closes. Extends CV-01 from one valve to the whole unit. | API 521 utility failure; general practice | High | review |
| SYS-04 | **Start-up, shutdown and maintenance connections** | Nitrogen purge, steam-out or flushing, depressuring to flare, and draining to a closed system wherever the inventory is hazardous. | General practice; owner standards differ | Medium | review |
| SYS-05 | **Each safety trip is independent and complete** | A trip has its own sensor, logic and final element, separate from the control loop it backs up. Extends INS-06. | IEC 61511 / ISA-84 | High | auto |
| SYS-06 | **Product and intermediate quality can be checked** | A sample point on every product leaving the battery limit and on key intermediates. An analyzer where a controller acts on quality. | General practice | High | auto (sample points), review (analyzers) |

---

## 2. Traits

| ID | Trait | Triggered rules: what the P&ID must show | Source | Conf. | Check |
|---|---|---|---|---|---|
| TR-01 | **Holds a liquid level** | Level control, or a SYS-01 basis. High and low level alarms. A local level gauge. Where a trip acts on level, a level transmitter separate from the control one (also SYS-05). Where overfilling could push liquid into a vapour line or a flare, a high-high level trip. | Plantwide control; API 2350 for tanks; IEC 61511 | High | auto |
| TR-02 | **Feeds a pump** (derived from lines) | Low-low level trip of the pumps it feeds, proposed as a hold. A vortex breaker on the outlet nozzle, as a note. A note on minimum elevation for NPSH. | API 610 / 686 practice; general practice | Medium (trip), High (vortex breaker) | auto |
| TR-03 | **Contains gas or vapour** | Pressure control, or a SYS-01 basis. A local pressure gauge. A high pressure alarm. | Plantwide control | High | auto |
| TR-04 | **Has heat input** (steam, hot oil, fired, electric) | The heat input is controlled from a process variable, not only by a flow setpoint. A high-pressure or high-temperature cutoff of the heat input, proposed as a hold. Abnormal heat input and fire are listed under SYS-02. Steam users also follow STM-01 to STM-06. | API 521; general practice | High | auto (control), review (cutoff) |
| TR-05 | **Has heat removal** (cooling water, air, refrigerant) | Coolant return temperature indicator. Loss of cooling is listed under SYS-02. Where loss of cooling causes a runaway or overpressure, a trip is proposed as a hold. | API 521 | High | auto |
| TR-06 | **Two fluids at different pressures** (any exchanger) | Tube rupture is listed under SYS-02. Relief on the low-pressure side is required unless that side's corrected hydrotest pressure is at least the high-pressure side's design pressure. The direction of contamination is stated, for example process into cooling water. | API 521 | High | auto |
| TR-07 | **Can be blocked in liquid-full and heated** | Thermal relief. Extends REL-04 to the cold side of exchangers and to lines between two block valves exposed to sun or tracing. | API 521; existing REL-04 | High | auto |
| TR-08 | **Rotating machine** | Isolation on both sides. A discharge check valve. Minimum-flow or surge protection. A seal system shown by plan number. Casing vent and drain. Local start and stop, and running status. On large machines, vibration and bearing temperature monitoring. | API 610, 617, 682, 670 | High | auto (most), review (monitoring threshold) |
| TR-09 | **Positive displacement** | Relief on the discharge, before the first block valve. Existing PMP-04, extended to compressors and blowers. | API 674 / 675 / 618 | High | auto |
| TR-10 | **Reacting inventory** | Redundant temperature measurement. A feed cutoff trip on high temperature or high pressure, proposed as a hold. An emergency cooling, quench or kill system where the chemistry allows. A hold stating that runaway relief sizing (DIERS method) is needed. Inerting where flammable. | CCPS guidelines; DIERS | Medium | review |
| TR-11 | **Hazardous inventory** (flammable or toxic; derived from fluid hazards) | Vents and drains closed to flare or a closed drain where operational. VD-03 second barrier. Emergency isolation valves on large inventories, proposed as a hold. A note on gas detection. | API 521; owner standards | Medium | auto (routing), review (EIV) |
| TR-12 | **Light ends or flashing liquid** (vapour pressure above atmospheric at ambient, such as LPG) | **Two valves on every drain**, the second often quick-closing. No open-ended drains. Water draw-off where free water can collect. Stronger than VD-03, which accepts a cap. | API 2510; general LPG practice | Medium to High | auto |
| TR-13 | **Combustion** | A burner management system shown as a package, with fuel double block and vent, flame detection and purge. A hold stating that a specialist package is required. | NFPA 85 / 86; API 556 | High | auto (the flag) |
| TR-14 | **Atmospheric or low-pressure storage** | Pressure/vacuum relief (PVRV) and emergency venting. Overfill protection by an independent high-high level. A flame arrester where the vapour space is flammable. A note on dikes or bunds. | API 2000, API 2350, NFPA 30 | High | auto |
| TR-15 | **Vacuum service** | Designed for full vacuum, or a vacuum breaker. The vacuum source is controlled, for example by bleed or motive steam. Air leakage is considered as a non-condensable load. | API 521; general practice | Medium | review |
| TR-16 | **Handles solids** | Level by a non-contacting method, not a bridle. Anti-bridging means. Rotary valve or airlock isolation. A note on dust explosion venting or suppression, proposed as a hold. | NFPA 652 / 68 / 69 | Medium | review |
| TR-17 | **Fouling or plugging service** | Differential pressure indication across filters and strainers. Flush connections. A spare or bypass where it must be cleaned online. | General practice | High | auto (DP), review |
| TR-18 | **Two liquid phases** | A boot or interface level with its own control, and a water draw-off to the right drain system. | General practice | High | review |
| TR-19 | **Can freeze, solidify or turn waxy** | Heat tracing and insulation code on the line. Drains at low points. | General practice | High | review |

---

## 3. Families

Each family lists its default traits and the few rules only it needs. Priority 1 is what to write first:
these families cover most chemical plant P&IDs.

| ID | Family | Default traits | Family-specific rules | Priority |
|---|---|---|---|---|
| FAM-VSL | **Vessels and drums** (drums, separators, knock-out drums, receivers, spheres and bullets) | TR-01, TR-03, plus TR-02, TR-11, TR-12, TR-18 when derived | Demister noted where vapour carryover matters. A knock-out drum before a compressor needs a high-high level trip of the compressor. A drum that floats on another unit's pressure states it (SYS-01). | 1 |
| FAM-COL | **Columns** (distillation, absorbers, strippers, scrubbers) | TR-01 (sump), TR-03; the reboiler and condenser bring TR-04 and TR-05 | **Pressure control by a named scheme**: flooded condenser, hot-vapour bypass, coolant throttling, vent or inert bleed, or vacuum. Column, condenser, drum and reboiler are treated as one relief system. Tray numbering, with the top, bottom and feed trays and each nozzle's tray. Differential pressure across the column or each bed. A temperature profile: at least top, bottom and the control tray. | 1 |
| FAM-HX | **Heat exchangers** (shell-and-tube, plate, double-pipe, hairpin, air coolers, condensers, reboilers) | TR-06, TR-07, plus TR-04 or TR-05 by duty | Which side is which fluid is stated. Air coolers: fan and louvre control and a fan running indication. Condensers: a vent for gases that don't condense. Reboilers: see the variants in section 5. | 1 |
| FAM-PMP | **Pumps** | TR-08; TR-09 for positive displacement | Existing PMP-01 to PMP-07, plus a seal plan number and casing vent and drain. | 1 |
| FAM-RXR | **Reactors** (stirred tank, fixed bed, tubular, fluidised bed) | TR-10, TR-01 or TR-03, TR-04 / TR-05, TR-11 | Agitator failure is a SYS-02 cause and an interlock with the feed. Catalyst loading and unloading connections. Bed temperature profile on fixed beds. | 2 |
| FAM-CMP | **Compressors and blowers** (centrifugal, reciprocating, screw, blowers) | TR-08, TR-03; TR-09 for positive displacement | Centrifugal: anti-surge control with a recycle valve and cooler. Suction knock-out drum with a high-high level trip. Interstage cooling and knock-out. Lube and seal oil shown as a package. Discharge temperature trip. | 2 |
| FAM-TNK | **Storage** (atmospheric tanks, floating roof, silos and bins) | TR-14, TR-01, TR-11 when hazardous; TR-16 for silos and bins | Floating roof: roof drain and seal. Blanketing gas control where inerted. | 2 |
| FAM-PKG | **Vendor packages** (skids, lube systems, chillers, refrigeration, dosing) | none | A package boundary with tie-in points. Only what crosses the boundary is shown, with "see vendor P&ID". Interface signals such as run status and common trip. | 2 |
| FAM-FRD | **Fired equipment** (fired heaters, boilers, thermal oxidisers, incinerators) | TR-13, TR-04 | Low pass flow trip on each heater pass. Draft and stack temperature. Snuffing steam. | 3 |
| FAM-CLG | **Cooling and refrigeration** (cooling towers, chillers) | TR-05 for users; TR-01 basin | Basin level and makeup. Blowdown. Chemical treatment connections. Fan control. A chiller is usually FAM-PKG. | 3 |
| FAM-FLR | **Flare and relief disposal** (flares, knock-out drums, seal drums) | TR-01, TR-03 | Purge gas. Liquid seal or molecular seal. Pilots and ignition. No valves in the flare path, or car-sealed open. A hold stating that a specialist design is required. | 3 |
| FAM-VAC | **Vacuum systems** (vacuum pumps, ejectors) | TR-15, TR-08 for pumps | Ejector motive steam control. Inter- and after-condensers. Seal liquid for liquid-ring pumps. | 3 |
| FAM-SOL | **Solids and separation** (filters, centrifuges, cyclones, dryers, conveyors, clarifiers) | TR-16, TR-17 | Centrifuge: inerting and an interlock with the feed. Dryer: exhaust treatment and dust handling. Clarifier: sludge withdrawal and rake drive torque. | 3 |
| DRV | **Drivers and accessories** (motors, steam turbines, agitators) | Attached to their machine, not standalone | Steam turbine: overspeed trip and a trip and throttle valve. Agitator: running status, with the interlock in its parent family. | with parent |

---

## 4. Mapping the model's equipment kinds to families

All 28 kinds in `EquipmentKind` (`scripts/pidgen/model.py`):

| Kind | Family | Notes |
|---|---|---|
| vessel, drum | FAM-VSL | |
| sphere | FAM-VSL | Pressure storage; also gets TR-12 when holding LPG. |
| column | FAM-COL | |
| scrubber | FAM-COL | Unless it is a venturi or spray type, then FAM-VSL. |
| reactor | FAM-RXR | |
| tank | FAM-TNK | |
| silo, bin | FAM-TNK | Solids variant, with TR-16. |
| exchanger, condenser, reboiler, air-cooler | FAM-HX | Condensers and reboilers also belong to their column's relief system. |
| heater | **ambiguous** | Fired heater goes to FAM-FRD. Electric or steam heater goes to FAM-HX. Needs a `type` to choose. |
| pump-centrifugal, pump-pd | FAM-PMP | |
| compressor, blower | FAM-CMP | |
| vacuum-pump | FAM-VAC | |
| cooling-tower | FAM-CLG | |
| filter, dryer, conveyor | FAM-SOL | |
| package | FAM-PKG | |
| motor, turbine, agitator | DRV | |
| other | none | Gets the SYS and derived TR rules, plus the "check by hand" flag. |

**Kinds the model is missing.** The symbol library already has symbols for some of these. Others are
common plant equipment with no symbol yet. Adding them makes the mapping complete:
- **Symbol exists:** flare, ejector, cyclone, centrifuge, clarifier.
- **No symbol yet:** chiller, boiler, thermal oxidiser, evaporator, crystallizer, adsorber bed,
  three-phase separator.

---

## 5. Variants (examples)

A variant names its family and lists only what it changes.

- **Reboilers (FAM-HX):**
  - **Kettle:** level is controlled on the overflow side of the weir, and product is drawn from there.
  - **Thermosiphon:** no level of its own; the column sump level drives circulation.
  - **Forced circulation:** adds a pump, which brings TR-08.
  - **Condensate handling:** a steam trap for small duties, and a condensate pot with level control
    for large ones. The duty that divides them is a policy setting in the profile, not a fixed number.
- **Column pressure control (FAM-COL):** each of the five schemes is a template. Choosing one is a
  judgment call recorded as a `basis`.
- **Compressors (FAM-CMP):** centrifugal brings anti-surge. Reciprocating brings discharge relief,
  pulsation dampeners and valve temperature monitoring. Screw brings discharge relief and an oil
  separator.
- **Tanks (FAM-TNK):** fixed roof, floating roof, inert-blanketed.

---

## 6. How it plugs into the code

- `scripts/pidgen/families.py`: the kind-to-family table, each family's default traits, and the rules
  that derive traits from the model. It works the same way `symbol_map.py` does for symbols.
- `Equipment` gets an optional `traits` override (add or remove, each with a `basis`) and, for
  ambiguous kinds such as `heater`, a `type`.
- The `auto` rules go in `scripts/pidgen/rules/`, under the same `test_practices.py` contract that
  keeps the documents and the code in step.
- New templates: column pressure control schemes, a condensate pot, a sample station, an LPG drain
  (two valves), a low-low level pump trip, compressor anti-surge.
- `check_model` reports equipment with no family as a finding, so the long tail is visible rather
  than silently passed.

---

## 7. Questions for the reviewer

1. **Priority order:** are columns, drums, exchangers and pumps the right families to write first,
   or do you draw something else more often?
2. **Trips:** should low-low level pump trips and similar safeguards be proposed as holds (current
   draft), or added by default with an option to remove them?
3. **Light ends:** what definition of light-ends service should trigger two-valve drains (TR-12)? A
   vapour pressure threshold, a list of fluids, or the fluid's `hazards`?
4. **Packages:** draw vendor packages as a boundary with tie-ins only, or show their internals when
   known?
5. **Confidence:** which rules marked Medium or Low do you want verified against a source before they
   are written?
