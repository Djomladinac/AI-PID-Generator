# Review: TK-101 Hydrolysate hold tank and transfer pumps

Model: `examples/tk101/model.json`

## 1. Engineering practices (check_model)

None.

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

## The set (check_set)

None.

## Assumptions register

- line 1001 XV-103 (CV-02): On/off SIS trip valve; tested and maintained at shutdown, so no block valves or bypass
- line 1005 LV-101 (-): Fail closed holds inventory; on air failure the tank cannot drain the pumps dry, and LSHH-103 trips the feed on high level

## Holds

- PSV-101 set pressure and size pending relief study.
