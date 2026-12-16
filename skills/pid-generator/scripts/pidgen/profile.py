"""The drawing standard profile: line numbering, codes, sheet and design policy.

A profile is a JSON file in ``assets/profiles/``. It holds everything that
varies between companies and stays fixed within a project:

- the line number format, the service codes, the piping classes and the insulation codes
- which hazards count as hazardous
- the policy settings that tune the practice rules
- the sheet: its size, its zone grid and how pipe sizes are written (inch or DN)

Pipe sizes are always nominal pipe sizes in inches inside the model, the rules and
the policy thresholds. A profile with ``"units": {"size": "DN"}`` only changes how a
size is written and read: 3 is drawn as DN80, and DN80 is read back as 3.
"""

from __future__ import annotations

import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Optional

PROFILE_DIR = Path(__file__).resolve().parents[2] / "assets" / "profiles"


def format_size(inches: float) -> str:
    """0.75 -> '3/4', 1.5 -> '1-1/2', 3 -> '3'. Sizes are nominal pipe sizes."""
    whole = int(inches)
    frac = Fraction(inches - whole).limit_denominator(8)
    if frac == 0:
        return str(whole)
    if whole == 0:
        return f"{frac.numerator}/{frac.denominator}"
    return f"{whole}-{frac.numerator}/{frac.denominator}"


#: NPS (inches) -> DN (mm), ISO 6708 / EN 10220 nominal size pairs. A lookup, not x 25.4.
NPS_TO_DN = {
    0.25: 8, 0.375: 10, 0.5: 15, 0.75: 20, 1: 25, 1.25: 32, 1.5: 40, 2: 50, 2.5: 65, 3: 80,
    3.5: 90, 4: 100, 5: 125, 6: 150, 8: 200, 10: 250, 12: 300, 14: 350, 16: 400, 18: 450,
    20: 500, 22: 550, 24: 600, 28: 700, 30: 750, 32: 800, 36: 900, 40: 1000, 42: 1050, 48: 1200,
}
DN_TO_NPS = {dn: nps for nps, dn in NPS_TO_DN.items()}


def nps_to_dn(inches: float) -> int:
    try:
        return NPS_TO_DN[float(inches)]
    except KeyError:
        raise ValueError(f"no DN for nominal pipe size {inches} in; use a standard size") from None


def parse_size(text: str) -> float:
    m = re.fullmatch(r"(\d+)(?:-(\d+)/(\d+))?|(\d+)/(\d+)", text.strip())
    if not m:
        raise ValueError(f"not a pipe size: {text!r}")
    if m.group(4):
        return int(m.group(4)) / int(m.group(5))
    whole = int(m.group(1))
    return whole + (int(m.group(2)) / int(m.group(3)) if m.group(2) else 0)


def geometry_for_size(w: float, h: float):
    """The geometry of the profile whose sheet is w x h units, or None. For checks that see only the SVG."""
    try:
        from .furniture import Geometry
    except ImportError:
        from furniture import Geometry  # noqa: E402  (run as a plain script)

    for f in sorted(PROFILE_DIR.glob("*.json")):
        try:
            sheet = json.loads(f.read_text(encoding="utf-8")).get("sheet", {})
        except (OSError, ValueError):
            continue
        g = Geometry.from_sheet(sheet)
        if abs(g.w - w) < 1 and abs(g.h - h) < 1:
            return g
    return None


class Profile:
    def __init__(self, data: dict):
        self.data = data
        self.name: str = data["name"]
        self.services: dict = data["services"]
        self.specs: dict = data["specs"]
        self.insulation: dict = data.get("insulation", {})
        self.hazardous: set[str] = set(data.get("hazardous", []))
        self.policy: dict = data.get("policy", {})
        self.sheet: dict = data.get("sheet", {})
        self.size_unit: str = data.get("units", {}).get("size", "in")
        ln = data["line_number"]
        self._fmt: str = ln["format"]
        self._ins_fmt: str = ln.get("insulation_suffix", "")
        self._re = self._build_regex()

    @classmethod
    def load(cls, name_or_path: str = "isa-ansi-d") -> "Profile":
        p = Path(name_or_path)
        if not p.suffix:
            p = PROFILE_DIR / f"{name_or_path}.json"
        with open(p, encoding="utf-8") as f:
            return cls(json.load(f))

    # ---------------------------------------------------------- line numbers

    def line_number(self, line) -> str:
        s = self._fmt.format(size=self.size_token(line.size), service=line.service, seq=line.seq, spec=line.spec)
        if line.insulation:
            s += self._ins_fmt.format(insulation=line.insulation)
        return s

    def _build_regex(self):
        groups = {
            "size": (r"(?P<size>\d+)" if self.size_unit == "DN" else r"(?P<size>\d+(?:-\d+/\d+)?|\d+/\d+)"),
            "service": r"(?P<service>[A-Z]+)",
            "seq": r"(?P<seq>[0-9]+[A-Z]?)",
            "spec": r"(?P<spec>[A-Z0-9]+)",
            "insulation": r"(?P<insulation>[A-Z]+)",
        }

        def compile_part(fmt: str) -> str:
            out, pos = [], 0
            for m in re.finditer(r"\{(\w+)\}", fmt):
                out.append(re.escape(fmt[pos:m.start()]))
                out.append(groups[m.group(1)])
                pos = m.end()
            out.append(re.escape(fmt[pos:]))
            return "".join(out)

        ins = f"(?:{compile_part(self._ins_fmt)})?" if self._ins_fmt else ""
        return re.compile(f"^{compile_part(self._fmt)}{ins}$")

    def parse_line_number(self, text: str) -> Optional[dict]:
        m = self._re.match(text.strip())
        if not m:
            return None
        d = m.groupdict()
        if self.size_unit == "DN":
            dn = int(d["size"])
            if dn not in DN_TO_NPS:
                return None
            d["size"] = DN_TO_NPS[dn]
        else:
            d["size"] = parse_size(d["size"])
        return d

    # ---------------------------------------------------------- sizes

    def size_token(self, inches: float) -> str:
        """The size as it goes into a line number or a list column: '3' (inch) or '80' (DN)."""
        return str(nps_to_dn(inches)) if self.size_unit == "DN" else format_size(inches)

    def size_text(self, inches: Optional[float]) -> str:
        """The size as written beside a symbol or in a message: 3" or DN80."""
        if not inches:
            return "?"
        return f"DN{nps_to_dn(inches)}" if self.size_unit == "DN" else f'{format_size(inches)}"'

    def size_heading(self) -> str:
        return "Size (DN)" if self.size_unit == "DN" else "Size (in)"

    # ---------------------------------------------------------- sheet

    def geometry(self):
        """The sheet geometry (furniture.Geometry) this profile draws on."""
        from .furniture import Geometry

        return Geometry.from_sheet(self.sheet)

    # ---------------------------------------------------------- policy helpers

    def spec_class(self, spec: Optional[str]) -> Optional[int]:
        s = self.specs.get(spec or "")
        return s.get("class") if s else None

    def is_hazardous(self, fluid) -> bool:
        return bool(fluid) and bool(self.hazardous & set(fluid.hazards))
