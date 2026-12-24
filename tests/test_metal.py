"""Checks on the folded steel brackets. Run with `python -m pytest`."""

from math import dist, pi

import cadquery as cq
import ezdxf
import pytest
from ezdxf import bbox

from build_metal import write_dxf
from cad import parts
from cad.params import HOLES, OUTLET_BANKS, OUTLET_PITCH, PDU_BOTTOM, PDU_LENGTH, PDU_TOP, SCREW_HEIGHTS, U
from metal import sheet
from metal.params import *


@pytest.fixture(scope="module")
def lower():
    return sheet.lower()


@pytest.fixture(scope="module")
def pattern():
    return sheet.flat()


def overlap(a, b):
    return a.val().intersect(b.val()).Volume()


def cylinder(radius, length, y, z):
    return cq.Workplane("XZ", origin=(0, y, z)).circle(radius).extrude(length)


def test_one_valid_solid_and_one_flat_blank(lower, pattern):
    for solid in (lower, sheet.upper(), pattern[0]):
        assert solid.val().isValid()
        assert solid.solids().size() == 1


def test_folded_part_and_flat_pattern_agree(lower, pattern):
    """They differ only by the bends, where the neutral line isn't at mid thickness."""
    flat, bends = pattern
    length = sum(dist(b.start, b.end) for b in bends)
    extra = length * T * (pi / 2 * (R + T / 2) - sheet.BA)
    assert lower.val().Volume() - flat.val().Volume() == pytest.approx(extra, abs=0.01)


def test_blank_has_the_expected_size(pattern):
    box = pattern[0].val().BoundingBox()
    tall = (FRONT_WALL + (-FRONT + T) - sheet.BD) + -PLATE_END - sheet.BD
    assert box.ylen == pytest.approx(tall, abs=0.01)
    wide = 2 * CHEEK_DEPTH + IN_WIDTH + 2 * T - 2 * sheet.BD
    assert box.xlen == pytest.approx(wide, abs=0.01)


def test_flanges_reach_the_limit_of_a_narrow_die():
    for outside in (FRONT_WALL, LIP, CHEEK_END, CHEEK_DEPTH):
        assert outside >= 8.6  # 2 mm steel on a V12 die


def test_holes_keep_clear_of_the_bends():
    least = 3 * T + R
    cheek_line = sheet.PLATE_HALF + sheet.BA / 2
    assert (0 - SLOT_W / 2) - (SHIFT - cheek_line) >= least
    assert (SHIFT + cheek_line) - (EARTH_HOLE[0] + EARTH_DIAMETER / 2) >= least
    assert (sheet.BA / 2 - sheet.S) - (SCREWS[0] + SLOT_TRAVEL + SLOT_W / 2) >= least
    assert WINDOW_FRONT - sheet.FRONT_LINE >= least
    assert (sheet.LIP_TAN + sheet.BA / 2) - max(b for _, b in TABS) - SLOT_CLEAR >= least


def test_screws_meet_rack_holes_and_washers_sit_flat(lower):
    for z in SCREW_HEIGHTS:
        assert min(abs(z % U - h) for h in HOLES) < 0.05
    for z in SCREWS:
        for move in (-SLOT_TRAVEL, 0, SLOT_TRAVEL):
            assert overlap(lower, cylinder(3, 30, 10, z + move)) < 1e-6
        # An 18 mm washer, then a clear path for the screwdriver
        assert overlap(lower, cylinder(9.1, 60, -T - 0.01, z)) < 1e-6


def placed_pdu():
    """The PDU against the rear lips, with the coating's thickness left between them."""
    return parts.pdu().translate((SHIFT, REAR - COAT, 0))


def test_play_after_coating():
    assert IN_WIDTH - 2 * COAT - PDU_WIDTH == pytest.approx(1.0)
    assert IN_DEPTH - 2 * COAT - PDU_DEPTH == pytest.approx(1.6)


def test_square_end_does_not_ride_up_on_the_front_radius():
    gap = IN_DEPTH - 2 * COAT - PDU_DEPTH
    radius = R - COAT
    lift = radius - (radius**2 - (radius - gap) ** 2) ** 0.5 if gap < radius else 0
    assert lift < 0.05


def test_whole_kit_goes_together(lower):
    pdu = placed_pdu().translate((0, 0, PDU_BOTTOM))
    plug = parts.power_plug().translate((SHIFT, REAR - COAT - PDU_DEPTH / 2, PDU_TOP + 2))
    for bracket in (lower.translate((0, 0, PDU_BOTTOM - COAT)), sheet.upper().translate((0, 0, PDU_TOP + COAT))):
        for x, y in ((0, 0), (-0.4, -0.2), (0.4, -0.2)):
            assert overlap(bracket, pdu.translate((x, y, 0))) < 1e-3
        assert overlap(bracket, plug) < 1e-3


def test_front_wall_clears_outlets_and_earth_screw():
    centre, count = OUTLET_BANKS[-1]
    first_outlet = PDU_LENGTH - centre - (count - 1) / 2 * OUTLET_PITCH
    assert first_outlet - 12 - (FRONT_WALL - T) > 5
    assert FRONT_WALL_LEFT - (-20 + 4) > 5


def test_dxf_is_closed_and_full_size(pattern, tmp_path):
    path = tmp_path / "blank.dxf"
    write_dxf(pattern[0], path)
    doc = ezdxf.readfile(path)
    assert doc.units == ezdxf.units.MM
    ends, seen = {}, set()
    for item in doc.modelspace():
        kind = item.dxftype()
        assert kind in ("LINE", "ARC", "CIRCLE")
        if kind == "CIRCLE":
            continue
        a, b = (item.dxf.start, item.dxf.end) if kind == "LINE" else (item.start_point, item.end_point)
        a, b = ((round(p.x, 3), round(p.y, 3)) for p in (a, b))
        key = (kind, *sorted((a, b)))
        assert key not in seen, "doubled line"
        seen.add(key)
        for p in (a, b):
            ends[p] = ends.get(p, 0) + 1
    assert set(ends.values()) == {2}
    box = bbox.extents(doc.modelspace())
    real = pattern[0].val().BoundingBox()
    assert box.size.x == pytest.approx(real.xlen, abs=0.05)
    assert box.size.y == pytest.approx(real.ylen, abs=0.05)
