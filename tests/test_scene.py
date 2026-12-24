"""Checks that the viewer's assembly steps are possible: no part passes through another."""

import pytest

from build import STEPS, scene
from cad import parts
from metal import sheet

SOLIDS = {
    "lower-bracket": sheet.lower,
    "upper-bracket": sheet.upper,
    "pdu": parts.pdu,
    "power-plug": parts.power_plug,
    "screw": lambda: parts.rack_screw(16),
    "washer": parts.washer,
    "cage-nut": parts.cage_nut,
    "rail": parts.rail,
}


def spots(path, count=8):
    """Offsets along the path, from taken apart to in place."""
    for a, b in zip(path, path[1:]):
        for i in range(count):
            yield [p + (q - p) * i / count for p, q in zip(a, b)]
    yield path[-1]


@pytest.mark.parametrize("step", range(len(STEPS)))
def test_parts_move_in_without_passing_through_others(step):
    shapes = {name: make().val() for name, make in SOLIDS.items()}
    items = [i for i in scene()["items"] if i["mesh"] in shapes and i.get("mirror", [1, 1, 1]) == [1, 1, 1]]
    fixed = [i for i in items if i.get("step", -1) < step]
    for item in (i for i in items if i.get("step") == step):
        for offset in spots(item["path"]):
            at = tuple(a + o for a, o in zip(item["at"], offset))
            moving = shapes[item["mesh"]].translate(at)
            for other in fixed:
                if item["mesh"] == "cage-nut" and other["mesh"] == "rail":
                    continue  # the nut's ears clip through the hole
                if item["mesh"] == "screw" and other["mesh"] == "cage-nut":
                    continue  # the threads mesh
                shape = shapes[other["mesh"]].translate(tuple(other["at"]))
                assert moving.intersect(shape).Volume() < 1e-3, (item["name"], other["name"], offset)
