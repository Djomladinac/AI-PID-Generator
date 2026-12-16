"""Read a PFD drawn by the PFD generator into a starter P&ID model.

    python -m pidgen.from_pfd pfd.svg -o model.json [--sheet P&ID-101]

The PFD's SVG names its symbols (``data-symbol``) but not its lines, so the
topology is recovered from geometry:

- **Equipment**: every ``equipment/*`` symbol, tagged from the nearest tag-like
  text, named from the text under the tag. Its position on the PFD is scaled
  onto the P&ID sheet as ``at``.
- **Lines**: every process line (a solid coloured path). Each end lands on
  equipment (a nozzle on the face it meets), a pump (suction or discharge), the
  middle of another line (a tee), or the sheet edge (a battery limit or utility
  header, named from the label beside it). The path's order is its flow
  direction, as the PFD draws arrowheads at the end.
- **Items**: valves and fittings whose symbol sits on a line, in order along it.
  A body with an actuator is a control valve; its tag and fail position come
  from the label beside it (``TV-101 (FC)``).
- **Instruments**: every balloon, tagged from the letters and number inside it.
  A short lead from a balloon to a line or to equipment makes it a tap on that
  line or a nozzle on that equipment.
- **Loops**: from the dashed signal lines: measurement to controller to valve,
  and controller to controller for a cascade.
- **Fluids**: from the line colour: process, steam or condensate, cooling
  water, gas.

The result is a *starter*: a PFD leaves out what a P&ID must show (isolation,
vents and drains, line sizes, piping classes, relief). Every line gets a
placeholder size and the profile's first piping class, and the model's
``holds`` say so. Check the starter against the PFD picture, fix what geometry
got wrong, then follow the normal workflow: templates, ``elaborate``, ``check``.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Optional

from . import check_layout
from .draw import PFD_BLUE as BLUE, PFD_CYAN as CYAN, PFD_GREEN as GREEN, PFD_RUST as RUST
from .isa import parse_isa_tag
from .model import PidModel
from .profile import Profile

TAG = re.compile(r"\b([A-Z]{1,4}-\d{2,5}[A-Z]?)\b")
FAIL = re.compile(r"\((FO|FC|FL|FI)\)")
EQUIPMENT_KIND = [
    ("pump-positive", "pump-pd"), ("pump", "pump-centrifugal"), ("column", "column"), ("reboiler", "reboiler"),
    ("exchanger", "exchanger"), ("air-cooler", "air-cooler"), ("tank", "tank"), ("vessel-horizontal", "drum"),
    ("vessel", "vessel"), ("reactor", "reactor"), ("compressor", "compressor"), ("blower", "blower"),
    ("filter", "filter"), ("fired-heater", "heater"),
]
SHEET_AREA = (120.0, 380.0, 2600.0, 2060.0)   # where PFD content is scaled to on an ANSI D P&ID sheet


def content_area(profile_name: str = "isa-ansi-d") -> tuple:
    """Where PFD content is scaled to on the profile's sheet: the drawing area less a margin."""
    x0, y0, x1, y1 = Profile.load(profile_name).geometry().draw_area
    return (x0 + 40.0, y0 + 40.0, x1 - 100.0, y1 - 60.0)
NEAR = 10.0


def _kind_of(sid: str) -> str:
    name = sid.split("/", 1)[1]
    return next((k for key, k in EQUIPMENT_KIND if name.startswith(key)), "other")


def _center(box):
    return ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)


def _in_box(p, box, pad=0.0):
    return box[0] - pad <= p[0] <= box[2] + pad and box[1] - pad <= p[1] <= box[3] + pad


def _box_dist(p, box):
    dx = max(box[0] - p[0], 0, p[0] - box[2])
    dy = max(box[1] - p[1], 0, p[1] - box[3])
    return math.hypot(dx, dy)


def _seg_project(p, a, b):
    """(distance from p to segment ab, distance along ab of the foot)."""
    ax, ay = a
    bx, by = b
    L2 = (bx - ax) ** 2 + (by - ay) ** 2
    if L2 == 0:
        return math.hypot(p[0] - ax, p[1] - ay), 0.0
    t = max(0.0, min(1.0, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L2))
    fx, fy = ax + t * (bx - ax), ay + t * (by - ay)
    return math.hypot(p[0] - fx, p[1] - fy), t * math.sqrt(L2)


def _on_path(p, pts, tol=NEAR):
    """Distance along the polyline where p lies on it, or None."""
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
        d, s = _seg_project(p, a, b)
        if d <= tol:
            return acc + s
        acc += math.hypot(b[0] - a[0], b[1] - a[1])
    return None


def _side(p, box) -> str:
    gaps = {"left": abs(p[0] - box[0]), "right": abs(p[0] - box[2]), "up": abs(p[1] - box[1]),
            "down": abs(p[1] - box[3])}
    return min(gaps, key=gaps.get)


class Reader:
    def __init__(self, svg_path):
        self.placed, self.texts, self.pipes, self.thin, self.sheet = check_layout.collect(str(svg_path))
        self.w, self.h = self.sheet[2], self.sheet[3]
        self.equipment, self.items, self.bubbles = [], [], []
        for p in self.placed:
            if p["id"].startswith("equipment/"):
                self.equipment.append(p)
            elif p["id"].startswith("instruments/bubble"):
                self.bubbles.append(p)
            elif p["id"].startswith(("valves/", "fittings/", "instruments/")):
                self.items.append(p)
        self.issues: list[str] = []

    # -------------------------------------------------------------- texts

    def _free_texts(self):
        return [t for t in self.texts if not t["inside"]]

    def _near_text(self, box, pattern=TAG, within=120.0, used=()):
        best = None
        for t in self._free_texts():
            m = pattern.search(t["s"])
            if not m or id(t) in used:
                continue
            d = _box_dist(_center(t["box"]), box)
            if d <= within and (best is None or d < best[0]):
                best = (d, t, m)
        return best

    def _below(self, t, n=2):
        """Up to n text lines stacked under t."""
        out, cur = [], t
        for _ in range(n):
            nxt = [u for u in self._free_texts() if 0 < u["box"][1] - cur["box"][3] < 14
                   and min(u["box"][2], cur["box"][2]) - max(u["box"][0], cur["box"][0]) > 0]
            if not nxt:
                break
            cur = min(nxt, key=lambda u: u["box"][1])
            out.append(cur["s"])
        return out

    def _edge_label(self, p):
        """The label beside a line that runs off the sheet: upper-case words on the same side of the
        sheet, closest in height to where the line leaves."""
        left = p[0] < self.w / 2
        best = None
        for t in self._free_texts():
            x0, y0, x1, y1 = t["box"]
            words = t["s"]
            if y0 < 0.1 * self.h or not re.match(r"[A-Z][A-Z]+( [A-Z(][A-Z)]*)*", words)                     or len(re.findall(r"[A-Z]", words)) < 4 or TAG.search(words):
                continue
            if (left and x0 > 0.2 * self.w) or (not left and x1 < 0.8 * self.w):
                continue
            dy = abs((y0 + y1) / 2 - p[1])
            if dy < 45 and (best is None or dy < best[0]):
                best = (dy, re.split(r"[^A-Za-z0-9 ()/&,.'\-]", words)[0].strip())
        return best[1] if best else "boundary"

    # ---------------------------------------------------------------- read

    def read(self, sheet: str, title: Optional[str], profile: str = "isa-ansi-d") -> dict:
        self.profile = profile
        used = set()
        eq = []
        for k, p in enumerate(self.equipment, 1):
            hit = self._near_text(p["body"] if p.get("body") else p["box"], used=used, within=160)
            tag = hit[2].group(1) if hit else f"EQ-{k}"
            if hit:
                used.add(id(hit[1]))
            under = self._below(hit[1]) if hit else []
            eq.append({"sym": p, "tag": tag, "kind": _kind_of(p["id"]), "name": under[0].title() if under else tag,
                       "size": under[1] if len(under) > 1 else None, "nozzles": []})
        self.eq = eq

        bubbles = {}
        for b in self.bubbles:
            inside = sorted((t for t in self.texts if t["inside"] and _in_box(_center(t["box"]), b["box"])),
                            key=lambda t: t["box"][1])
            if len(inside) >= 2:
                tag = f"{inside[0]['s']}-{inside[1]['s']}"
            elif inside:
                tag = inside[0]["s"]
            else:
                self.issues.append(f"a balloon at {_center(b['box'])} has no tag")
                continue
            loc = {"instruments/bubble-dcs": "dcs", "instruments/bubble-field": "field",
                   "instruments/bubble-panel": "panel", "instruments/bubble-plc": "plc",
                   "instruments/bubble-sis": "sis"}.get(b["id"], "field")
            bubbles[tag] = {"sym": b, "location": loc}
        self.bubble_tags = bubbles

        process = [p for p in self.pipes if not p["signal"] and not p.get("internal")]
        signals = [p for p in self.pipes if p["signal"]]
        lines = []
        for k, p in enumerate(process):
            lines.append({"pipe": p, "seq": str(1001 + k), "items": []})
        # Items on lines, in order along them.
        for it in self.items:
            c = _center(it["box"])
            for ln in lines:
                s = _on_path(c, ln["pipe"]["pts"], tol=NEAR)
                if s is not None:
                    ln["items"].append((s, it))
                    break
            else:
                self.issues.append(f"{it['id']} at ({c[0]:.0f},{c[1]:.0f}) is not on a line")
        # Ends.
        fluids = {}
        out_lines = []
        # Every end first: an end on another line adds a tee to it, so no line's items are final
        # until all ends are known.
        for ln in lines:
            pts = ln["pipe"]["pts"]
            ln["ends"] = [self._end(pts[0], ln, lines, "from"), self._end(pts[-1], ln, lines, "to")]
        for ln in lines:
            ends = ln["ends"]
            fl = self._fluid(ln["pipe"].get("stroke"), ends)
            fluids[fl[0]] = fl
            ln["service"] = fl[3]
            off = [e for e in ends if e.split(":")[0] in ("bl", "utility")]
            if not fl[0].startswith("PROC") and off and not any(
                    re.search(r"STEAM|CONDENSATE|WATER|NITROGEN|AIR|HEADER|BOUNDARY", e.upper()) for e in off):
                self.issues.append(f"line {ln['seq']}: drawn as {fl[1].lower()} but labelled '{off[0]}'; "
                                   f"check its fluid")
            items = []
            for s, it in sorted(ln["items"], key=lambda x: x[0]):
                d = {"id": "tee", "tee": it["tee"]} if it.get("tee") else self._item(it)
                d["_pos"] = s
                items.append(d)
            # A utility line onto equipment (a coil, a jacket) carries its own fluid on that nozzle.
            if not fl[0].startswith("PROC"):
                for ep in ends:
                    tag, _, nid = ep.partition(":")
                    e = next((x for x in eq if x["tag"] == tag), None)
                    if e is not None:
                        for n in e["nozzles"]:
                            if n["id"] == nid:
                                n["fluid"] = fl[0]
            ln.update({"from": ends[0], "to": ends[1], "fluid": fl[0], "model_items": items})
            out_lines.append(ln)
        # Taps: leads from balloons to lines or equipment.
        instruments = {}
        for tag, b in bubbles.items():
            instruments[tag] = {"tag": tag, "location": b["location"]}
        for lead in self.thin:
            a, z = lead["pts"]
            for P, Q in ((a, z), (z, a)):
                tag = next((t for t, b in bubbles.items() if _in_box(P, b["sym"]["box"], 3)), None)
                if not tag:
                    continue
                host = next((ln for ln in out_lines if _on_path(Q, ln["pipe"]["pts"], tol=4) is not None), None)
                if host is not None:
                    s = _on_path(Q, host["pipe"]["pts"], tol=4)
                    host["model_items"].append({**self._tap(tag), "_s": s})
                    break
                e = next((e for e in eq if _in_box(Q, e["sym"]["box"], 3)), None)
                if e is not None:
                    nid = f"N{len(e['nozzles']) + 1}"
                    e["nozzles"].append({"id": nid, "service": "instrument", "size": 1,
                                         "side": _side(Q, e["sym"]["box"]),
                                         "items": [self._tap(tag)]})
                    break
        # Order taps among the items along each line.
        for ln in out_lines:
            ordered = [(x.pop("_s") if "_s" in x else x.pop("_pos", 0.0), x) for x in ln["model_items"]]
            ln["model_items"] = [x for _, x in sorted(ordered, key=lambda q: q[0])]
        loops = self._loops(signals, bubbles, out_lines)
        return self._model(sheet, title, eq, out_lines, fluids, instruments, loops)

    @staticmethod
    def _tap(tag) -> dict:
        """A temperature element goes in a thermowell; anything else gets a tap with a root valve."""
        return {"kind": "thermowell", "tag": tag} if tag.startswith("T") else {"kind": "tap", "tag": tag, "root": "gate"}

    def _item(self, it) -> dict:
        sid, full = it["id"], it.get("full") or it["id"]
        hit = self._near_text(it["box"], within=60)
        tag = hit[2].group(1) if hit else None
        fail = None
        if hit:
            m = FAIL.search(hit[1]["s"])
            fail = m.group(1) if m else None
        c = _center(it["box"])
        if "actuators/" in full:
            d = {"kind": "control_valve", "type": sid.rsplit("/", 1)[1], "tag": tag, "fail": fail or "FC"}
            if not fail:
                d["basis"] = [{"rule": "CV-01", "reason": "Fail position not shown on the PFD; FC is a placeholder"}]
        elif sid.startswith("valves/bodies/"):
            d = {"kind": "valve", "type": sid.rsplit("/", 1)[1], "role": "block"}
        elif "check" in sid:
            d = {"kind": "check_valve"}
        elif "psv" in sid or "relief" in sid:
            d = {"kind": "psv", "tag": tag}
        elif "steam-trap" in sid:
            d = {"kind": "steam_trap", "type": "ft"}
        elif "restriction-orifice" in sid or "orifice" in sid:
            d = {"kind": "flow_element", "type": "orifice", "tag": tag} if tag and tag.startswith("FE") else \
                {"kind": "restriction_orifice", "tag": tag}
        elif "strainer" in sid:
            d = {"kind": "strainer", "type": "y"}
        else:
            d = {"kind": "other", "note": f"PFD symbol {sid}"}
        return {k: v for k, v in d.items() if v is not None}

    def _end(self, p, ln, lines, which) -> str:
        for e in self.eq:
            box = e["sym"].get("body") or e["sym"]["box"]
            if _in_box(p, e["sym"]["box"], 6):
                if e["kind"].startswith("pump"):
                    return f"{e['tag']}:{'suction' if which == 'to' else 'discharge'}"
                side = _side(p, box)
                nid = f"N{len(e['nozzles']) + 1}"
                e["nozzles"].append({"id": nid, "size": None, "side": side, "service": "inlet" if which == "to"
                                     else "outlet"})
                return f"{e['tag']}:{nid}"
        for other in lines:
            if other is ln:
                continue
            s = _on_path(p, other["pipe"]["pts"], tol=4)
            if s is not None:
                tid = f"T-{other['seq']}-{len([x for x in other['items'] if x[1].get('tee')]) + 1}"
                other["items"].append((s, {"id": "tee", "tee": tid, "box": (p[0], p[1], p[0], p[1])}))
                return f"tee:{tid}"
        if p[0] < 0.1 * self.w or p[0] > 0.9 * self.w or p[1] < 0.1 * self.h or p[1] > 0.9 * self.h:
            label = re.sub(r"^(FROM|TO)\s+", "", self._edge_label(p)).capitalize()
            utility = re.search(r"HEADER|STEAM|CONDENSATE|COOLING WATER|NITROGEN|AIR", label.upper())
            return f"{'utility' if utility else 'bl'}:{label}"
        self.issues.append(f"line {ln['seq']} {which} end at ({p[0]:.0f},{p[1]:.0f}) lands on nothing")
        return f"open:{which} end"

    def _fluid(self, stroke, ends):
        text = " ".join(ends).upper()
        off = " ".join(e for e in ends if e.split(":")[0] in ("bl", "utility")).upper()
        if stroke != BLUE and re.search(r"FEED|PRODUCT|STORAGE|BOTTOMS|DISTILLATE|RECOVERY", off):
            # The label names a process stream: it wins over the colour (a PFD may colour a hot feed).
            return ("PROC", "Process liquid", "liquid", "PL")
        if stroke == RUST:
            if "CONDENSATE" in text or "TRAP" in text:
                return ("SC", "Steam condensate", "condensate", "SC")
            return ("LPS", "Low-pressure steam", "steam", "LS")
        if stroke == CYAN:
            supply = "SUPPLY" in text or ends[0].split(":")[0] in ("bl", "utility")
            return ("CW", "Cooling water", "liquid", "CWS" if supply else "CWR")
        if stroke == GREEN:
            if "NITROGEN" in text or " N2" in text:
                return ("N2", "Nitrogen", "gas", "N")
            return ("PROCV", "Process vapour", "vapor", "PG")
        return ("PROC", "Process liquid", "liquid", "PL")

    def _loops(self, signals, bubbles, lines):
        def who(p):
            t = next((t for t, b in bubbles.items() if _in_box(p, b["sym"]["box"], 4)), None)
            if t:
                return t
            for it in self.items:
                if _in_box(p, it["box"], 14):
                    hit = self._near_text(it["box"], within=60)
                    return hit[2].group(1) if hit else None
            return None

        edges = []
        for s in signals:
            a, b = who(s["pts"][0]), who(s["pts"][-1])
            if a and b and a != b:
                edges.append((a, b))
        loops = []
        for tag in bubbles:
            p = parse_isa_tag(tag)
            if not p or "C" not in p.letters[1:]:
                continue
            ins = [a for a, b in edges if b == tag]
            outs = [b for a, b in edges if a == tag]
            meas = next((a for a in ins if (parse_isa_tag(a) and "C" not in parse_isa_tag(a).letters[1:])), None)
            master = next((a for a in ins if a != meas), None)
            if not meas or not outs:
                self.issues.append(f"controller {tag}: signals do not show a full loop")
                continue
            loops.append({"id": f"{p.letters[0]}-{p.number}", "measurement": meas, "controller": tag,
                          "final": outs, "_master": master})
        by_ctrl = {lp["controller"]: lp["id"] for lp in loops}
        for lp in loops:
            m = lp.pop("_master")
            if m in by_ctrl:
                lp["master"] = by_ctrl[m]
                lp["kind"] = "cascade"
        return loops

    # --------------------------------------------------------------- model

    def _model(self, sheet, title, eq, lines, fluids, instruments, loops) -> dict:
        x0, y0, x1, y1 = content_area(getattr(self, "profile", "isa-ansi-d"))
        kx, ky = (x1 - x0) / self.w, (y1 - y0) / self.h
        k = min(kx, ky)

        def at(c):
            return [round(x0 + c[0] * k), round(y0 + c[1] * k)]

        equipment = []
        for e in eq:
            d = {"tag": e["tag"], "name": e["name"], "kind": e["kind"], "sheet": sheet,
                 "at": at(_center(e["sym"]["box"])), "nozzles": []}
            if e["size"]:
                d["size"] = e["size"]
            if e["kind"].startswith("pump"):
                d["nozzles"] = [{"id": "suction", "service": "suction"}, {"id": "discharge", "service": "discharge"}]
            for n in e["nozzles"]:
                n = {kk: v for kk, v in n.items() if v is not None}
                d["nozzles"].append(n)
            equipment.append(d)
        out_lines = []
        for ln in lines:
            items = []
            for x in ln["model_items"]:
                x = {kk: v for kk, v in x.items() if not kk.startswith("_")}
                if x.get("id") == "tee":
                    x = {"kind": "tee", "id": x["tee"]}
                items.append(x)
            fl = fluids[ln["fluid"]]
            out_lines.append({"seq": ln["seq"], "size": 2, "service": ln["service"], "spec": "A1A", "fluid": fl[0],
                              "from": ln["from"], "to": ln["to"], "items": items,
                              "basis": [{"reason": "Size and piping class are placeholders: the PFD does not give them"}]})
        insts = list(instruments.values())
        return {
            "schema_version": "0.1",
            "project": "From PFD",
            "title": title or "P&ID from PFD",
            "profile": getattr(self, "profile", "isa-ansi-d"),
            "fluids": [{"id": f[0], "name": f[1], "phase": f[2], "utility": not f[0].startswith("PROC")} for f in fluids.values()],
            "equipment": equipment,
            "lines": out_lines,
            "instruments": insts,
            "loops": loops,
            "sheets": [{"number": sheet, "title": title or "P&ID from PFD"}],
            "holds": [
                "Starter model read from a PFD: line sizes, piping classes, design conditions and fluid hazards are "
                "placeholders to be set.",
                "Isolation, vents, drains, relief and instrument details are not on a PFD: add them with templates "
                "and elaborate.",
            ],
        }


def read_pfd(svg_path, sheet="P&ID-101", title=None, profile="isa-ansi-d") -> tuple[dict, list[str]]:
    r = Reader(svg_path)
    model = r.read(sheet, title, profile)
    return model, r.issues


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("svg")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--sheet", default="P&ID-101")
    ap.add_argument("--title")
    ap.add_argument("--profile", default="isa-ansi-d", help="drawing standard profile, e.g. isa-a1-metric")
    a = ap.parse_args(argv)
    model, issues = read_pfd(a.svg, a.sheet, a.title, a.profile)
    PidModel.model_validate(model)
    Path(a.out).write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
    print(f"{len(model['equipment'])} equipment, {len(model['lines'])} lines, {len(model['instruments'])} instruments, "
          f"{len(model['loops'])} loops -> {a.out}")
    for i in issues:
        print(f"CHECK  {i}")
    print("Next: compare it with the PFD, then add what a P&ID needs (templates, `pidgen elaborate`, `pidgen check`).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
