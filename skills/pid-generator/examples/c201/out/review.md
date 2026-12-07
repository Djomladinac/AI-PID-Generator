# Review: C-201 Depropanizer

Model: `examples/c201/model.json`

## 1. Engineering practices (check_model)

None.

## P&ID-000 (legend)

Sheet: `PID-000.svg`

No findings.

## P&ID-101

Sheet: `PID-101.svg`

### Builder (what it could not place well)

None.

### Drawing against model (check_drawing)

None.

### Layout (check_layout)

None.

### Visual review

Look at `PID-101.png` whole, then at each close-up, against `references/review-checklist.md`:

- `review/PID-101-D8-C6.png` (zones D8 to C6)
- `review/PID-101-D6-C4.png` (zones D6 to C4)
- `review/PID-101-D4-C2.png` (zones D4 to C2)
- `review/PID-101-B8-A6.png` (zones B8 to A6)
- `review/PID-101-B6-A4.png` (zones B6 to A4)
- `review/PID-101-B4-A2.png` (zones B4 to A2)

## P&ID-102

Sheet: `PID-102.svg`

### Builder (what it could not place well)

None.

### Drawing against model (check_drawing)

None.

### Layout (check_layout)

None.

### Visual review

Look at `PID-102.png` whole, then at each close-up, against `references/review-checklist.md`:

- `review/PID-102-D8-C6.png` (zones D8 to C6)
- `review/PID-102-D6-C4.png` (zones D6 to C4)
- `review/PID-102-D4-C2.png` (zones D4 to C2)
- `review/PID-102-B8-A6.png` (zones B8 to A6)
- `review/PID-102-B6-A4.png` (zones B6 to A4)
- `review/PID-102-B4-A2.png` (zones B4 to A2)

## P&ID-103

Sheet: `PID-103.svg`

### Builder (what it could not place well)

None.

### Drawing against model (check_drawing)

None.

### Layout (check_layout)

None.

### Visual review

Look at `PID-103.png` whole, then at each close-up, against `references/review-checklist.md`:

- `review/PID-103-D8-C6.png` (zones D8 to C6)
- `review/PID-103-D6-C4.png` (zones D6 to C4)
- `review/PID-103-D4-C2.png` (zones D4 to C2)
- `review/PID-103-B8-A6.png` (zones B8 to A6)
- `review/PID-103-B6-A4.png` (zones B6 to A4)
- `review/PID-103-B4-A2.png` (zones B4 to A2)

## The set (check_set)

None.

Connector pairs:

- line 2010: TO on P&ID-101 (D2) -> P&ID-102 (D8); FROM on P&ID-102 (D8) -> P&ID-101 (D2)
- line 2030: TO on P&ID-102 (B2) -> P&ID-101 (C8); FROM on P&ID-101 (C8) -> P&ID-102 (B2)
- line 2050: TO on P&ID-101 (A2) -> P&ID-103 (B8); FROM on P&ID-103 (B8) -> P&ID-101 (A2)
- line 2051: TO on P&ID-103 (D8) -> P&ID-101 (B2); FROM on P&ID-101 (B2) -> P&ID-103 (D8)
- line 2095: TO on P&ID-103 (C2) -> P&ID-101 (B2); FROM on P&ID-101 (B2) -> P&ID-103 (C2)
- signal LIC-201>LV-201: TO on P&ID-101 (A7) -> P&ID-103 (B3); FROM on P&ID-103 (B3) -> P&ID-101 (A7)
- signal TIC-203>FIC-202: TO on P&ID-101 (B3) -> P&ID-102 (B3); FROM on P&ID-102 (B3) -> P&ID-101 (B3)

## Outputs

```
DEXPI 2.0.1 export: 1094 objects, valid (XSD 0 errors, metamodel 0 errors)
Local classes (no DEXPI 2.0.1 class): PipeCap
Not carried by DEXPI here (design_conditions_as_text): 4: C-201, E-201, V-202, E-203
Not carried by DEXPI here (insulation_code): 6: 2010 (IH), 2050 (IH), 2051 (IH), 5001 (IP), 5002 (IP), 5001B (IP)
Not carried by DEXPI here (set_pressure): 1: PSV-201 (20 barg)
Not carried by DEXPI here (valve_position): 7: line 2060 item 0 gate (CSO), line 2060 item 3 gate (CSO), line 2001B item 0 globe (NC), line 2040B item 0 globe (NC), line 2030B item 0 globe (NC), line 5001B item 0 globe (NC), line 2090B item 0 globe (NC)
```

Lists: `lists/equipment-list.csv`, `lists/line-list.csv`, `lists/instrument-index.csv`, `lists/valve-list.csv`, `lists/connector-list.csv`, `lists/lists.xlsx`

PDF: C-201-set.pdf: 4 pages, vector

## Assumptions register

- E-201 (REL-01): Shell side has no isolation from C-201, so PSV-201 protects it
- line 2001 FV-201 (-): Fail closed stops feed to the column on air failure
- line 2040 LV-202 (-): Fail closed holds the reflux drum inventory for the reflux pumps
- line 2030 FV-202 (-): Fail open keeps reflux on the column on air failure, so the column does not lose its overhead control
- line 2090 LV-201 (-): Fail closed holds the column bottoms inventory; the reboiler cannot run dry

## Holds

- PSV-201 set pressure and size pending relief study.
- Reflux pump minimum flow to be confirmed with vendor.
