"""Build the files for the folded steel brackets.

    python build_metal.py

metal/shop/   STEP (folded, governs), DXF (flat, for reference) and the PDF drawing
metal/print/  the same folded shapes as STL, laid flat for a plastic test print
"""

from math import atan2, degrees
from pathlib import Path

import cadquery as cq
import ezdxf

from build import flat as lay_flat
from metal import drawing, sheet
from metal.params import REVISION, T

ROOT = Path(__file__).parent / "metal"
STEM = f"rev{REVISION}_DC01_{T:.0f}mm"


def write_dxf(solid, path):
    """Write the outline of the flat pattern as lines, arcs and circles, at 1:1 in mm."""
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    doc.layers.add("CUT")
    space = doc.modelspace()
    style = {"layer": "CUT"}
    for edge in solid.faces(">Z").edges().vals():
        a, b = edge.startPoint(), edge.endPoint()
        if edge.geomType() == "LINE":
            space.add_line((a.x, a.y), (b.x, b.y), style)
        elif edge.geomType() == "CIRCLE":
            c, r = edge.arcCenter(), edge.radius()
            if edge.IsClosed():
                space.add_circle((c.x, c.y), r, style)
                continue
            m = edge.positionAt(0.5)
            if (b - a).cross(m - a).z > 0:  # DXF arcs run anticlockwise
                a, b = b, a
            start, end = (degrees(atan2(p.y - c.y, p.x - c.x)) for p in (a, b))
            space.add_arc((c.x, c.y), r, start, end, style)
        else:
            raise ValueError(f"cannot write a {edge.geomType()} edge")
    doc.saveas(path)


def main():
    shop, prints = ROOT / "shop", ROOT / "print"
    shop.mkdir(parents=True, exist_ok=True)
    prints.mkdir(exist_ok=True)
    parts = {"lower": sheet.lower(), "upper": sheet.upper()}
    for name, solid in parts.items():
        cq.exporters.export(solid, str(shop / f"{name}-bracket_{STEM}_qty1.step"))
        cq.exporters.export(lay_flat(solid), str(prints / f"{name}-folded-test.stl"), tolerance=0.02, angularTolerance=0.1)
    beds = []
    for x, solid in zip((0, 72), parts.values()):
        solid = lay_flat(solid)
        box = solid.val().BoundingBox()
        beds.append(solid.translate((x - box.xmin, -box.ymin, 0)).val())
    cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound(beds)), str(prints / "both-folded-test.stl"), tolerance=0.02, angularTolerance=0.1)
    pattern, _ = sheet.flat()
    write_dxf(pattern, shop / f"bracket-blank_{STEM}_qty2_reference.dxf")
    drawing.save(shop / f"brackets-drawing_rev{REVISION}.pdf")


if __name__ == "__main__":
    main()
