"""Checks that the kit still fits after a size changes. Run with `python -m pytest`."""

import pytest

from build import flat
from cad import parts
from cad.params import *


@pytest.fixture(scope="module")
def placed():
    low = parts.bracket().translate((0, 0, PDU_BOTTOM))
    high = parts.upper_bracket().translate((0, 0, PDU_TOP))
    pdu = parts.pdu().translate((SHIFT, -STANDOFF, PDU_BOTTOM))
    plug = parts.power_plug().translate((SHIFT, -STANDOFF - PDU_DEPTH / 2, PDU_TOP + 2))
    screws = [parts.rack_screw().translate((0, -parts.BACK, z)) for z in SCREW_HEIGHTS]
    return dict(low=low, high=high, pdu=pdu, plug=plug, screws=screws)


def overlap(a, b):
    return a.val().intersect(b.val()).Volume()


def test_every_screw_meets_a_standard_hole():
    for z in SCREW_HEIGHTS:
        assert min(abs(z % U - h) for h in HOLES) < 0.05


def test_nothing_overlaps(placed):
    for cup in (placed["low"], placed["high"]):
        assert overlap(cup, placed["pdu"]) < 1e-3
        assert overlap(cup, placed["plug"]) < 1e-3
        for screw in placed["screws"]:
            assert overlap(cup, screw) < 1e-3
    assert overlap(placed["pdu"], placed["plug"]) < 1e-3
    for screw in placed["screws"]:
        assert overlap(screw, placed["plug"]) < 1e-3


def test_lips_clear_the_outlets():
    outlet_half_width = 13.5
    assert parts.IN_W - HOOK - outlet_half_width > 5


def test_each_bracket_is_one_solid_that_fits_a_180_mm_bed():
    for solid in (parts.bracket(), parts.upper_bracket()):
        box = flat(solid).val().BoundingBox()
        assert len(solid.solids().vals()) == 1
        assert max(box.xlen, box.ylen, box.zlen) < 180
        assert abs(box.zmin) < 1e-6
