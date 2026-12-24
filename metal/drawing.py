"""The A3 workshop drawing: folded views on sheet 1, flat pattern on sheet 2."""

import cadquery as cq
import matplotlib

matplotlib.use("Agg")
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from matplotlib.patches import Circle, Polygon
from OCP.BRepLib import BRepLib
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape

from . import sheet
from .params import *

PAGE = (420, 297)
MM = 72 / 25.4
INK, BEND, DIM = "black", "#b03a00", "#1f4e8c"


def _curves(shape):
    if shape is None or shape.IsNull():
        return []
    BRepLib.BuildCurves3d_s(shape)
    out = []
    for edge in cq.Shape.cast(shape).Edges():
        n = 2 if edge.geomType() == "LINE" else 24
        out.append([(p.x, p.y) for p in edge.positions([i / (n - 1) for i in range(n)])])
    return out


def _project(solid, towards, right, hidden=True):
    """Visible and hidden lines, looking from `towards`, with `right` to the right."""
    algo = HLRBRep_Algo()
    algo.Add(solid.val().wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*towards), gp_Dir(*right))))
    algo.Update()
    algo.Hide()
    lines = HLRBRep_HLRToShape(algo)
    seen = _curves(lines.VCompound()) + _curves(lines.OutLineVCompound())
    return seen, _curves(lines.HCompound()) if hidden else []


class Page:
    def __init__(self, title, number):
        self.fig = Figure(figsize=(PAGE[0] / 25.4, PAGE[1] / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, PAGE[0])
        self.ax.set_ylim(0, PAGE[1])
        self.ax.axis("off")
        self.line([(8, 8), (412, 8), (412, 289), (8, 289), (8, 8)], 0.7)
        self.text(14, 280, title, 13, weight="bold")
        self.text(406, 280, f"Sheet {number} of 2   Rev {REVISION}", 9, ha="right")

    def line(self, points, width=0.35, color=INK, style="-"):
        self.ax.plot([p[0] for p in points], [p[1] for p in points], style, lw=width * MM, color=color, solid_capstyle="round")

    def text(self, x, y, words, size=8, **more):
        self.ax.text(x, y, words, fontsize=size, **{"ha": "left", "va": "center", "color": INK, **more})


class View:
    """Draws in part coordinates at a scale, with (cx, cy) landing on the page at `at`."""

    def __init__(self, page, at, centre, scale=1.0):
        self.page, self.at, self.centre, self.scale = page, at, centre, scale

    def __call__(self, x, y):
        return self.at[0] + (x - self.centre[0]) * self.scale, self.at[1] + (y - self.centre[1]) * self.scale

    def draw(self, curves, **style):
        for curve in curves:
            self.page.line([self(*p) for p in curve], **style)

    def arrow(self, a, b):
        self.page.ax.annotate("", b, a, arrowprops=dict(arrowstyle="<|-|>", lw=0.5, color=DIM, shrinkA=0, shrinkB=0, mutation_scale=6))

    def across(self, x0, x1, y, at, words=None):
        """Horizontal dimension between x0 and x1, starting at height y and drawn at height `at`."""
        for x in (x0, x1):
            self.page.line([self(x, y), self(x, at)], 0.13, DIM)
        self.arrow(self(x0, at), self(x1, at))
        a, b = self((x0 + x1) / 2, at)
        self.page.text(a, b + 1.8, words or f"{abs(x1 - x0):.1f}".removesuffix(".0"), 7, ha="center", color=DIM)

    def up(self, y0, y1, x, at, words=None):
        for y in (y0, y1):
            self.page.line([self(x, y), self(at, y)], 0.13, DIM)
        self.arrow(self(at, y0), self(at, y1))
        a, b = self(at, (y0 + y1) / 2)
        self.page.text(a - 1.8, b, words or f"{abs(y1 - y0):.1f}".removesuffix(".0"), 7, ha="center", rotation=90, color=DIM)

    def note(self, point, to, words, **more):
        self.page.ax.annotate(words, self(*point), to, fontsize=7, color=DIM, va="center", **more, arrowprops=dict(arrowstyle="-|>", lw=0.5, color=DIM, shrinkA=1, shrinkB=0, mutation_scale=6))


def _third_angle(page, x, y):
    page.ax.add_patch(Circle((x, y), 4, fill=False, lw=0.9))
    page.ax.add_patch(Circle((x, y), 2, fill=False, lw=0.9))
    page.ax.add_patch(Polygon([(x + 8, y - 2), (x + 18, y - 4), (x + 18, y + 4), (x + 8, y + 2)], fill=False, lw=0.9))
    page.line([(x - 6, y), (x + 20, y)], 0.13, style="-.")
    page.text(x + 23, y, "Third angle projection", 7)


def _folded(page):
    part = sheet.lower()
    left, right = LEFT - T, RIGHT + T
    front = View(page, (95, 78), (SHIFT, -27))
    seen, hid = _project(part, (0, -1, 0), (1, 0, 0))
    front.draw(hid, width=0.13, style="--", color="#777777")
    front.draw(seen)
    front.across(LEFT, RIGHT, CHEEK_TOP, CHEEK_TOP + 7, f"{IN_WIDTH:.1f} INSIDE  (critical)")
    front.across(left, 0, PLATE_END, PLATE_END - 7)
    front.across(0, EARTH_HOLE[0], PLATE_END, PLATE_END - 7)
    front.up(PLATE_END, 0, left, left - 22)
    front.up(SCREWS[0], 0, left, left - 13)
    front.up(SCREWS[1], SCREWS[0], left, left - 13)
    front.up(0, CHEEK_TOP, left, left - 22)
    front.across(SHIFT + FRONT_WALL_LEFT, SHIFT + sheet.SHELF_HALF, 2, 10)
    front.note((3, SCREWS[1]), (152, 42), f"2 slots {SLOT_W} x {SLOT_W + 2 * SLOT_TRAVEL:.1f} long, for M6\n(critical: both on one centre line)")
    x, z = EARTH_HOLE
    front.note((x + 3.3, z), (152, 60), f"Ø{EARTH_DIAMETER} EARTH POINT\nmask Ø16 bare on BOTH faces")
    page.text(95, 21, "FRONT (seen from behind the rack)", 8, ha="center", weight="bold")

    top = View(page, (95, 190), (SHIFT, -30))
    seen, hid = _project(part, (0, 0, 1), (1, 0, 0))
    top.draw(hid, width=0.13, style="--", color="#777777")
    top.draw(seen)
    top.up(FRONT, REAR, left, left - 13, f"{IN_DEPTH:.1f} INSIDE (critical)")
    top.up(REAR, 0, left, left - 22, f"{-REAR:.1f}")
    top.up(-CHEEK_DEPTH, 0, right, right + 14)
    top.across(SHIFT - WINDOW_HALF, SHIFT + WINDOW_HALF, WINDOW_REAR, 9)
    top.up(WINDOW_FRONT, WINDOW_REAR, SHIFT + WINDOW_HALF, SHIFT + 7)
    page.text(95, 236, "TOP (mounting face at the top edge)", 8, ha="center", weight="bold")

    side = View(page, (232, 78), (30, -27))
    seen, hid = _project(part, (1, 0, 0), (0, 1, 0))
    side.centre = (-30, -27)
    side.draw(hid, width=0.13, style="--", color="#777777")
    side.draw(seen)
    side.across(-CHEEK_NARROW, 0, CHEEK_FOLD_TOP, -86)
    side.across(-CHEEK_END, 0, PLATE_END, -79)
    side.up(-T, FRONT_WALL - T, FRONT - T, FRONT - 9)
    side.across(REAR, 0, CHEEK_TOP, CHEEK_TOP + 7)
    page.text(232, 13, "RIGHT SIDE (mounting face on the right)", 8, ha="center", weight="bold")

    for name, solid, x, eye in (("LOWER  AP6003A-M-L", part, 215, (-1, -1.5, 0.9)), ("UPPER  AP6003A-M-U", sheet.upper(), 335, (-1, -1.5, 0.9))):
        seen, _ = _project(solid, eye, (1.5, -1, 0), hidden=False)
        xs = [p[0] for c in seen for p in c]
        ys = [p[1] for c in seen for p in c]
        View(page, (x, 200), ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2), 0.85).draw(seen)
        page.text(x, 262, name, 10, ha="center", weight="bold")
        page.text(x, 256, "quantity 1", 8, ha="center")
    page.text(275, 141, "The upper part is a MIRROR IMAGE of the lower one. Please make one of each.", 8, ha="center", color=BEND, weight="bold")

    notes = [
        "Purpose: holds one end of a 56 x 47 mm power strip upright on a rack rail.",
        "The inside sizes and the slots matter. Outside sizes don't.",
        f"Material: {MATERIAL}, {T:.0f} mm. Not electro-zinc plated.",
        "Sizes in mm, BEFORE coating. Inside bend radius R2 +/-0.5.",
        "Tolerance: +/-0.25 on one face, +/-0.4 across bends.",
        "Inside sizes marked critical: +0.6 / -0.2.",
        "All folds 90 degrees +/-1. Deburr all edges; no sharp corners.",
        "After folding, the four shelf tabs sit in the cheek slots.",
        "No welding. Take sizes not shown from the STEP file.",
        "Finish: powder coat, one coat, 60 to 80 microns, all faces.",
        "RAL colour to be confirmed. Hang from the lower slot.",
        "Mask the earth point, Ø16, bare metal on both faces.",
        f"Mark each part: number, rev {REVISION}, date.",
        "Radii and reliefs may change to suit tooling. Please ask before",
        "changing the inside sizes or the slot positions.",
        "DRAFT: NOT RELEASED FOR MANUFACTURE.",
    ]
    for i, words in enumerate(notes):
        page.text(300, 128 - 6 * i, words, 7.2, weight="bold" if words.startswith("DRAFT") else "normal", color=BEND if words.startswith("DRAFT") else INK)
    _third_angle(page, 306, 20)
    page.text(300, 32, "Scale 1:1 (pictures not to scale)", 7)


def _flat(page):
    solid, bends = sheet.flat()
    box = solid.val().BoundingBox()
    view = View(page, (150, 142), (0, (box.ymin + box.ymax) / 2), 1.15)
    seen, _ = _project(solid, (0, 0, 1), (1, 0, 0), hidden=False)
    view.draw(seen)
    order = {"front wall": 1, "left lip": 2, "right lip": 2, "shelf to plate": 3, "left cheek": 4, "right cheek": 5}
    for bend in bends:
        a, b = view(*bend.start), view(*bend.end)
        page.line([a, b], 0.25, BEND, "-.")
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        page.ax.add_patch(Circle((x, y), 3, fc="white", ec=BEND, lw=0.8, zorder=5))
        page.text(x, y, str(order[bend.name]), 7, ha="center", color=BEND, zorder=6)
    view.across(box.xmin, box.xmax, box.ymax, box.ymax + 10, f"{box.xlen:.1f} REF")
    view.up(box.ymin, box.ymax, box.xmin, box.xmin - 10, f"{box.ylen:.1f} REF")
    page.text(150, 24, "LOWER, seen from the face the PDU rests on. For the UPPER part, turn the same blank over.", 8, ha="center", weight="bold")
    notes = [
        ("Flat pattern for REFERENCE ONLY", True),
        ("The folded STEP file governs. Please work out the final", False),
        ("blank from your own tooling and bend deduction.", False),
        (f"Drawn with K = {K}, bend deduction {sheet.BD:.2f} mm per bend.", False),
        ("", False),
        ("Suggested fold order (the operator decides)", True),
        ("1  Front wall      UP      18 outside", False),
        ("2  Two lips         DOWN  10 outside", False),
        ("3  Shelf to plate  DOWN", False),
        ("4  Left cheek      DOWN", False),
        ("5  Right cheek    DOWN", False),
        ("In folds 4 and 5 the shelf tabs enter the cheek slots.", False),
        ("", False),
        ("Please check", True),
        ("a  The 10 mm lips need a narrow die, about V12.", False),
        ("b  Window and screw slots are 8 to 9.5 mm from bend lines.", False),
        ("c  In the last fold, the first cheek leans towards the punch.", False),
        ("    Its narrow part is 38 deep on a 61 wide base. The 55 deep", False),
        ("    part lies beyond the end of the fold.", False),
        ("d  Could any of these be made easier by a small change?", False),
        ("", False),
        ("DRAFT: NOT RELEASED FOR MANUFACTURE", True),
    ]
    for i, (words, bold) in enumerate(notes):
        page.text(272, 250 - 7 * i, words, 8, weight="bold" if bold else "normal")
    page.line([(272, 84), (290, 84)], 0.25, BEND, "-.")
    page.text(293, 84, "bend line, with fold order", 8)


def save(path):
    with PdfPages(path) as pdf:
        for number, (title, draw) in enumerate((("AP6003A rack brackets, folded steel", _folded), ("AP6003A rack brackets, flat pattern", _flat)), 1):
            page = Page(title, number)
            draw(page)
            pdf.savefig(page.fig)
