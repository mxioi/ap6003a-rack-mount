"""Build every part and write the files that the web viewer and a printer need.

    python build.py

docs/models/  STL meshes and scene.json, read by the viewer in docs/
print/        STL (laid flat, ready to slice) and STEP of the two brackets, and the PDU
"""

import json
from pathlib import Path

import cadquery as cq

from cad import parts
from cad.params import *

ROOT = Path(__file__).parent
MODELS = ROOT / "docs" / "models"
PRINT = ROOT / "print"

ORANGE, SLATE, STEEL, BRIGHT = "#d9773f", "#4a4f57", "#9aa1a9", "#d5d9dd"

# The order things go together. Each part below names the step it moves in.
STEPS = [
    ("Fit the cage nuts", "Clip four M6 cage nuts into the rear rail, from inside the rack. Skip this if your rail has threaded holes."),
    ("Offer up the lower bracket", "Hold it flat against the rail, with its cup facing up."),
    ("Screw it to the rail", "Two M6 screws go through the slots into the cage nuts. Push the bracket down as you tighten them."),
    ("Lower the PDU in", "It drops into the cup and rests on the ledge. No screws go into the PDU itself."),
    ("Slide the upper bracket on", "The same shape, mirrored. It caps the top of the PDU and leaves the power inlet open."),
    ("Squeeze and tighten", "Press the upper bracket down onto the PDU, then tighten its two screws. The slots give 3 mm of travel each way."),
    ("Plug in the power lead", "The lead goes in through the open end. Shown with a typical straight C19 plug."),
]


def scene():
    """Where each mesh goes. `path` lists offsets from taken apart to in place."""
    centre = -HOLE_COLUMNS / 2
    top = RACK_BOTTOM
    items = [
        dict(name="Lower bracket", mesh="lower-bracket", color=ORANGE, at=[0, 0, PDU_BOTTOM], step=1, path=[[0, -190, -70], [0, 0, 0]]),
        dict(name="APC AP6003A PDU", mesh="pdu", color=SLATE, at=[SHIFT, -STANDOFF, PDU_BOTTOM], step=3, path=[[0, -190, 60], [0, 0, 60], [0, 0, 0]]),
        dict(name="Upper bracket", mesh="upper-bracket", color=ORANGE, at=[0, 0, PDU_TOP], step=4, path=[[0, -190, 130], [0, 0, 70], [0, 0, 0]]),
        dict(name="Power lead (C19)", mesh="power-plug", color="#2f3338", at=[SHIFT, -STANDOFF - PDU_DEPTH / 2, PDU_TOP + 2], step=6, path=[[0, -190, 230], [0, 0, 160], [0, 0, 0]]),
    ]
    for i, z in enumerate(SCREW_HEIGHTS):
        low = i < 2
        apart = [0, -290, -70 if low else 130]
        items.append(dict(name="M6 x 30 rack screw", mesh="screw", color=BRIGHT, at=[0, -parts.BACK, z], step=2 if low else 5, path=[apart, [0, -45, 0], [0, 0, 0]], turns=4))
        items.append(dict(name="M6 cage nut", mesh="cage-nut", color=BRIGHT, at=[0, 0, z], step=0, path=[[0, 70, 0], [0, 0, 0]]))

    def rack(name, mesh, at, color=STEEL, mirror=None, group="rack"):
        items.append(dict(name=name, mesh=mesh, color=color, at=at, group=group, mirror=mirror or [1, 1, 1]))

    rack("Rear rail", "rail", [0, 0, top], group="rail")
    rack("Rear rail", "rail", [-HOLE_COLUMNS, 0, top], mirror=[-1, 1, 1])
    rack("Front rail", "rail", [0, RACK_DEPTH, top], mirror=[1, -1, 1])
    rack("Front rail", "rail", [-HOLE_COLUMNS, RACK_DEPTH, top], mirror=[-1, -1, 1])
    rack("Rack frame", "rack-frame", [centre, 0, top], color="#7d848c")
    for start, units in ((1, 4), (6, 2), (9, 2), (12, 1), (14, 2), (18, 1), (20, 2)):
        rack(f"Example {units}U equipment", f"equipment-{units}u", [centre, 60, top + start * U + 0.75], color="#5d646c", group="gear")

    return dict(
        steps=[dict(title=t, text=x) for t, x in STEPS],
        items=items,
        focus=[SHIFT, -30, (PDU_BOTTOM + PDU_TOP) / 2],
        lowerEnd=PDU_BOTTOM,
        upperEnd=PDU_TOP,
        rack=dict(centre=[centre, RACK_DEPTH / 2, top + RACK_UNITS * U / 2], height=RACK_UNITS * U),
    )


def flat(solid):
    """Turn a bracket so that its back lies on the print bed, at Z = 0."""
    return solid.rotate((0, 0, 0), (1, 0, 0), -90)


def main():
    MODELS.mkdir(parents=True, exist_ok=True)
    PRINT.mkdir(exist_ok=True)
    solids = {
        "lower-bracket": parts.bracket(),
        "upper-bracket": parts.upper_bracket(),
        "pdu": parts.pdu(),
        "screw": parts.rack_screw(),
        "cage-nut": parts.cage_nut(),
        "power-plug": parts.power_plug(),
        "rail": parts.rail(),
        "rack-frame": parts.rack_frame(),
        **{f"equipment-{n}u": parts.equipment(n) for n in (1, 2, 4)},
    }
    for name, solid in solids.items():
        cq.exporters.export(solid, str(MODELS / f"{name}.stl"), tolerance=0.05, angularTolerance=0.2)
        print("built", name)
    for name in ("lower-bracket", "upper-bracket"):
        cq.exporters.export(flat(solids[name]), str(PRINT / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(solids[name], str(PRINT / f"{name}.step"))
    cq.exporters.export(solids["pdu"], str(PRINT / "ap6003a-pdu.step"))
    (MODELS / "scene.json").write_text(json.dumps(scene(), indent=1) + "\n")


if __name__ == "__main__":
    main()
