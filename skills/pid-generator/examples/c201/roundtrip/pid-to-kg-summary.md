# C-201 depropanizer: process knowledge graph summary

Built from `C-201-set.pdf` (3 sheets) by pid-to-kg 0.1.0 on 2026-12-07. The graph has 249 nodes and 311 edges; this summary covers equipment-level flow, instruments and control loops. Query `graph.duckdb` or `graph.json` for pipe-segment and valve detail.

| Equipment | Instruments | Valves & fittings | Pipe segments | Control loops | Off-page links |
|---|---|---|---|---|---|
| 8 | 21 | 75 | 110 | 9 | 14 |

## Sheets

| Page | Drawing | Title | Type |
|---|---|---|---|
| 2 | P&ID-101 | C-201 DEPROPANIZER COLUMN | pid |
| 3 | P&ID-102 | E-201 OVERHEAD CONDENSER, V-202 REFLUX DRUM AND P-202A/B REFLUX PUMPS | pid |
| 4 | P&ID-103 | E-203 REBOILER AND P-203A/B BOTTOMS PUMPS | pid |

## Process flow (equipment to equipment)

Each line reads *upstream → downstream*, with the pipe lines and in-line items between them. Pipes, valves and instruments are collapsed; use `kg_query.py path` for the full route.

- **LPG FEED FROM STORAGE** → **C-201** (DEPROPANIZER): lines 3"-PL-2001-A3A, 3"-PL-2001B-A3A; through gate valve, spectacle blind, FE-201, globe valve
- **C-201** (DEPROPANIZER) → **E-203** (DEPROPANIZER REBOILER): lines 6"-PL-2050-A3A-IH; crosses sheets
- **C-201** (DEPROPANIZER) → **FLARE HEADER**: lines 3"-FL-2060-A3A; through gate valve, PSV-201, reducer, gate valve
- **C-201** (DEPROPANIZER) → **E-201** (DEPROPANIZER OVERHEAD CONDENSER): lines 8"-PG-2010-A3A-IH; crosses sheets
- **E-203** (DEPROPANIZER REBOILER) → **P-203A** (BOTTOMS PUMP): lines 4"-PL-2080-A3A, 4"-PL-2081-A3A; through gate valve, gate valve, strainer, reducer
- **E-203** (DEPROPANIZER REBOILER) → **P-203B** (BOTTOMS PUMP (SPARE)): lines 4"-PL-2080-A3A; through gate valve, gate valve, strainer, reducer
- **E-203** (DEPROPANIZER REBOILER) → **C-201** (DEPROPANIZER): lines 8"-PG-2051-A3A-IH; crosses sheets
- **E-203** (DEPROPANIZER REBOILER) → **LP CONDENSATE RETURN**: lines 1-1/2"-SC-5002-S1A-IP; through strainer, steam trap, check valve, ball valve
- **E-201** (DEPROPANIZER OVERHEAD CONDENSER) → **V-202** (REFLUX DRUM): lines 4"-PL-2011-A3A
- **E-201** (DEPROPANIZER OVERHEAD CONDENSER) → **COOLING WATER RETURN**: lines 6"-CWR-4002-W1A; through gate valve
- **P-203A** (BOTTOMS PUMP) → **C-201** (DEPROPANIZER): lines 3"-PL-2091-A3A, 3"-PL-2090-A3A, 2"-PL-2095-A3A; through reducer, check valve, gate valve, RO-203, gate valve; crosses sheets
- **P-203A** (BOTTOMS PUMP) → **BUTANE PRODUCT TO STORAGE**: lines 3"-PL-2091-A3A, 3"-PL-2090-A3A, 3"-PL-2090B-A3A; through reducer, check valve, gate valve, globe valve, spectacle blind, gate valve
- **P-203B** (BOTTOMS PUMP (SPARE)) → **C-201** (DEPROPANIZER): lines 3"-PL-2090-A3A, 2"-PL-2095-A3A; through reducer, check valve, gate valve, RO-203, gate valve; crosses sheets
- **P-203B** (BOTTOMS PUMP (SPARE)) → **BUTANE PRODUCT TO STORAGE**: lines 3"-PL-2090-A3A, 3"-PL-2090B-A3A; through reducer, check valve, gate valve, globe valve, spectacle blind, gate valve
- **V-202** (REFLUX DRUM) → **P-202A** (REFLUX PUMP): lines 4"-PL-2020-A3A, 4"-PL-2021-A3A; through gate valve, gate valve, strainer, reducer
- **V-202** (REFLUX DRUM) → **P-202B** (REFLUX PUMP (SPARE)): lines 4"-PL-2020-A3A; through gate valve, gate valve, strainer, reducer
- **P-202A** (REFLUX PUMP) → **PROPANE PRODUCT TO STORAGE**: lines 3"-PL-2031-A3A, 3"-PL-2030-A3A, 2"-PL-2040-A3A, 2"-PL-2040B-A3A; through reducer, check valve, gate valve, globe valve, spectacle blind, gate valve
- **P-202A** (REFLUX PUMP) → **C-201** (DEPROPANIZER): lines 3"-PL-2031-A3A, 3"-PL-2030-A3A, 3"-PL-2030B-A3A; through reducer, check valve, gate valve, FE-202, globe valve; crosses sheets
- **P-202B** (REFLUX PUMP (SPARE)) → **PROPANE PRODUCT TO STORAGE**: lines 3"-PL-2030-A3A, 2"-PL-2040-A3A, 2"-PL-2040B-A3A; through reducer, check valve, gate valve, globe valve, spectacle blind, gate valve
- **P-202B** (REFLUX PUMP (SPARE)) → **C-201** (DEPROPANIZER): lines 3"-PL-2030-A3A, 3"-PL-2030B-A3A; through reducer, check valve, gate valve, FE-202, globe valve; crosses sheets
- **COOLING WATER SUPPLY** → **E-201** (DEPROPANIZER OVERHEAD CONDENSER): lines 6"-CWS-4001-W1A; through gate valve
- **LP STEAM HEADER** → **E-203** (DEPROPANIZER REBOILER): lines 3"-LS-5001-S1A-IP, 3"-LS-5001B-S1A-IP; through gate valve, FE-203, globe valve

## Equipment

| Tag | Kind | Description | Fed by | Feeds | Status | Sheets |
|---|---|---|---|---|---|---|
| C-201 | column | DEPROPANIZER | E-203, LPG FEED FROM STORAGE, P-202A, P-202B, P-203A, P-203B | E-201, E-203, FLARE HEADER |  | P&ID-101 |
| E-201 | heat_exchanger | DEPROPANIZER OVERHEAD CONDENSER | C-201, COOLING WATER SUPPLY | COOLING WATER RETURN, V-202 |  | P&ID-102 |
| E-203 | heat_exchanger | DEPROPANIZER REBOILER | C-201, LP STEAM HEADER | C-201, LP CONDENSATE RETURN, P-203A, P-203B |  | P&ID-103 |
| P-202A | centrifugal_pump | REFLUX PUMP | V-202 | C-201, PROPANE PRODUCT TO STORAGE |  | P&ID-102 |
| P-202B | centrifugal_pump | REFLUX PUMP (SPARE) | V-202 | C-201, PROPANE PRODUCT TO STORAGE |  | P&ID-102 |
| P-203A | centrifugal_pump | BOTTOMS PUMP | E-203 | BUTANE PRODUCT TO STORAGE, C-201 |  | P&ID-103 |
| P-203B | centrifugal_pump | BOTTOMS PUMP (SPARE) | E-203 | BUTANE PRODUCT TO STORAGE, C-201 |  | P&ID-103 |
| V-202 | pressure_vessel | REFLUX DRUM | E-201 | P-202A, P-202B |  | P&ID-102 |

## Instruments

Location is where the instrument senses the process. Pipe locations read `line (upstream item -> downstream item)`.

| Tag | Variable | Function | Mounted | Senses | Loop |
|---|---|---|---|---|---|
| FE-201 | flow | element | field | in-line on 3"-PL-2001-A3A (spectacle blind -> gate valve) | F-201 |
| FE-202 | flow | element | field | in-line on 3"-PL-2030-A3A (gate valve -> gate valve) | F-202 |
| FE-203 | flow | element | field | in-line on 3"-LS-5001-S1A-IP (gate valve -> gate valve) | F-203 |
| FIC-201 | flow | controller | dcs |  | F-201 |
| FIC-202 | flow | controller | dcs |  | F-202 |
| FIC-203 | flow | controller | dcs |  | F-203 |
| FT-201 | flow | transmitter | field | 3"-PL-2001-A3A (FE-201 -> gate valve) | F-201 |
| FT-202 | flow | transmitter | field | 3"-PL-2030-A3A (FE-202 -> gate valve) | F-202 |
| FT-203 | flow | transmitter | field | 3"-LS-5001-S1A-IP (FE-203 -> gate valve) | F-203 |
| LG-201@P&ID-101 | level | gauge | field | 2"-P-2070-A3A (C-201 -> gate valve) | L-201@P&ID-101 |
| LIC-201@P&ID-101 | level | controller | dcs |  | L-201@P&ID-101 |
| LIC-202 | level | controller | dcs |  | L-202 |
| LT-201@P&ID-101 | level | transmitter | field | 2"-P-2070-A3A (C-201 -> gate valve) | L-201@P&ID-101 |
| LT-202 | level | transmitter | field | 2"-P-2071-A3A (V-202 -> V-202) | L-202 |
| PI-202A | pressure | indicator | field | 3"-PL-2031-A3A (reducer -> check valve) | P-202 |
| PI-202B | pressure | indicator | field | 3"-PL-2030-A3A (reducer -> check valve) | P-202 |
| PI-203A | pressure | indicator | field | 3"-PL-2091-A3A (reducer -> check valve) | P-203 |
| PI-203B | pressure | indicator | field | 3"-PL-2090-A3A (reducer -> check valve) | P-203 |
| PT-201 | pressure | transmitter | field | C-201 | P-201 |
| TIC-203 | temperature | controller | dcs |  | T-203 |
| TT-203 | temperature | transmitter | field | C-201 | T-203 |

## Control loops

| Loop | Type | Sensor(s) | Controller(s) | Final element(s) | Description |
|---|---|---|---|---|---|
| F-201 | control | FE-201, FT-201 | FIC-201 | FV-201 | Control loop F-201 (flow). Sensed by FE-201, FT-201 (in-line on 3"-PL-2001-A3A (spectacle blind -> gate valve); 3"-PL-2001-A3A (FE-201 -> gate valve)). Controlled by FIC-201 (dcs). Acts on FV-201 on 3"-PL-2001-A3A. |
| F-202 | control | FE-202, FT-202 | FIC-202 | FV-202 | Control loop F-202 (flow). Sensed by FE-202, FT-202 (in-line on 3"-PL-2030-A3A (gate valve -> gate valve); 3"-PL-2030-A3A (FE-202 -> gate valve)). Controlled by FIC-202 (dcs). Acts on FV-202 on 3"-PL-2030-A3A. |
| F-203 | control | FE-203, FT-203 | FIC-203 | FV-203 | Control loop F-203 (flow). Sensed by FE-203, FT-203 (in-line on 3"-LS-5001-S1A-IP (gate valve -> gate valve); 3"-LS-5001-S1A-IP (FE-203 -> gate valve)). Controlled by FIC-203 (dcs). Acts on FV-203 on 3"-LS-5001-S1A-IP. |
| L-201@P&ID-101 | control | LG-201@P&ID-101, LT-201@P&ID-101 | LIC-201@P&ID-101 |  | Control loop L-201@P&ID-101 (level). Sensed by LG-201@P&ID-101, LT-201@P&ID-101 (2"-P-2070-A3A (C-201 -> gate valve)). Controlled by LIC-201@P&ID-101 (dcs). |
| L-202 | control | LT-202 | LIC-202 | LV-202 | Control loop L-202 (level). Sensed by LT-202 (2"-P-2071-A3A (V-202 -> V-202)). Controlled by LIC-202 (dcs). Acts on LV-202 on 2"-PL-2040-A3A. |
| P-201 | monitoring | PT-201 |  |  | Monitoring loop P-201 (pressure). Sensed by PT-201 (C-201). |
| P-202 | monitoring | PI-202A, PI-202B |  |  | Monitoring loop P-202 (pressure). Sensed by PI-202A, PI-202B (3"-PL-2031-A3A (reducer -> check valve); 3"-PL-2030-A3A (reducer -> check valve)). |
| P-203 | monitoring | PI-203A, PI-203B |  |  | Monitoring loop P-203 (pressure). Sensed by PI-203A, PI-203B (3"-PL-2091-A3A (reducer -> check valve); 3"-PL-2090-A3A (reducer -> check valve)). |
| T-203 | control | TT-203 | TIC-203 |  | Control loop T-203 (temperature). Sensed by TT-203 (C-201). Controlled by TIC-203 (dcs). |

## Off-page connections

| Sheet | Connector | Direction | Other drawing | Linked to |
|---|---|---|---|---|
| P&ID-101 | P-202A/B REFLUX PUMPS | in | P&ID-102 | C-201 DEPROPANIZER (P&ID-102) |
| P&ID-101 | E-201 DEPROPANIZER OVERHEAD CONDENSER | out | P&ID-102 | C-201 DEPROPANIZER (P&ID-102) |
| P&ID-101 | LINE 3"-PL-2090-A3A | in | P&ID-103 | C-201 DEPROPANIZER (P&ID-103) |
| P&ID-101 | E-203 DEPROPANIZER REBOILER | in | P&ID-103 | C-201 DEPROPANIZER (P&ID-103) |
| P&ID-101 | E-203 DEPROPANIZER REBOILER | out | P&ID-103 | C-201 DEPROPANIZER (P&ID-103) |
| P&ID-101 | FIC-202 | out | P&ID-102 | TIC-203 (P&ID-102) |
| P&ID-101 | LV-201 | out | P&ID-103 | LIC-201 (P&ID-103) |
| P&ID-102 | C-201 DEPROPANIZER | in | P&ID-101 | E-201 DEPROPANIZER OVERHEAD CONDENSER (P&ID-101) |
| P&ID-102 | C-201 DEPROPANIZER | out | P&ID-101 | P-202A/B REFLUX PUMPS (P&ID-101) |
| P&ID-102 | TIC-203 | in | P&ID-101 | FIC-202 (P&ID-101) |
| P&ID-103 | C-201 DEPROPANIZER | in | P&ID-101 | E-203 DEPROPANIZER REBOILER (P&ID-101) |
| P&ID-103 | C-201 DEPROPANIZER | out | P&ID-101 | E-203 DEPROPANIZER REBOILER (P&ID-101) |
| P&ID-103 | C-201 DEPROPANIZER | out | P&ID-101 | LINE 3"-PL-2090-A3A (P&ID-101) |
| P&ID-103 | LIC-201 | in | P&ID-101 | LV-201 (P&ID-101) |

## Data quality

0 errors, 2 warnings and 5 informational items; see `qa_report.md`. Every node carries `confidence` and the sheet region it was read from (`provenance`). This graph was machine-extracted from drawings and must be verified by a qualified engineer before use in design, operations or safety work.
