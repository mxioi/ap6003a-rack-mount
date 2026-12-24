"""The folded bracket and its flat pattern, built from the same outlines.

Each panel is drawn flat, then either placed and joined with bends (`folded`) or
laid out with the bend allowance between panels (`flat`). Both therefore always
describe the same part.
"""

from dataclasses import dataclass
from math import pi

import cadquery as cq

from .params import *

BA = pi / 2 * (R + K * T)  # bend allowance at 90 degrees
BD = 2 * (R + T) - BA  # bend deduction
S = R + T  # outside setback

# Where each bend starts, and its line, half the allowance further on
FRONT_TAN = FRONT + R
FRONT_LINE = FRONT_TAN - BA / 2
SIDES = {"left": -1, "right": 1}
PLATE_HALF = IN_WIDTH / 2 - R  # plate centre to the start of each cheek's bend
NECK_HALF = PLATE_HALF + BA / 2 - RELIEF  # half width beside the cheeks' bend reliefs
SHELF_HALF = IN_WIDTH / 2 - SHELF_GAP
TAB_HALF = IN_WIDTH / 2 + T
LIP_TAN = REAR - R  # Y where a lip's bend starts on the cheek


@dataclass
class Bend:
    name: str
    direction: str  # seen on the flat pattern's drawn face
    start: tuple
    end: tuple


def _sheet(points):
    return cq.Workplane("XY").polyline(points).close().extrude(T)


def _round(solid, points, radius):
    """Round the thickness edges that pass through each (x, y)."""
    for x, y in points:
        box = cq.selectors.BoxSelector((x - 0.01, y - 0.01, -1), (x + 0.01, y + 0.01, T + 1))
        solid = solid.edges(box).fillet(radius)
    return solid


def _place(solid, origin, x_dir, normal):
    plane = cq.Plane(origin=origin, xDir=x_dir, normal=normal)
    return cq.Workplane(obj=solid.val().moved(cq.Location(plane)))


def _join(solids):
    body = solids[0]
    for solid in solids[1:]:
        body = body.union(solid, tol=1e-4)
    return body.clean()


# Panels, drawn flat with the drawn face at Z = T. X = 0 is the PDU's centre.


def _shelf():
    """Real X and Y, up to the start of its two bends."""
    half = [(NECK_HALF, -S), (NECK_HALF, -S - 4), (SHELF_HALF, -S - 4)]
    for a, b in sorted(TABS, reverse=True):
        half += [(SHELF_HALF, b), (TAB_HALF, b), (TAB_HALF, a), (SHELF_HALF, a)]
    notch = FRONT_LINE + RELIEF
    front = [
        (SHELF_HALF, FRONT_TAN),
        (FRONT_WALL_LEFT, FRONT_TAN),
        (FRONT_WALL_LEFT, notch),
        (FRONT_WALL_LEFT - 2.5, notch),
        (FRONT_WALL_LEFT - 2.5, FRONT_TAN),
        (-SHELF_HALF, FRONT_TAN),
    ]
    shelf = _sheet(half + front + [(-x, y) for x, y in reversed(half)])
    shelf = _round(shelf, [(FRONT_WALL_LEFT, notch), (FRONT_WALL_LEFT - 2.5, notch)], RELIEF_R)
    shelf = _round(shelf, [(k * NECK_HALF, -S - 4) for k in (-1, 1)], RELIEF_R)
    shelf = _round(shelf, [(-SHELF_HALF, FRONT_TAN)], CORNER)
    shelf = _round(shelf, [(k * SHELF_HALF, y) for k in (-1, 1) for tab in TABS for y in tab], TAB_R)
    window = cq.Workplane("XY", origin=(0, (WINDOW_REAR + WINDOW_FRONT) / 2, 0))
    window = window.rect(2 * WINDOW_HALF, WINDOW_REAR - WINDOW_FRONT).extrude(T).edges("|Z").fillet(WINDOW_RADIUS)
    return shelf.cut(window)


def _front_wall():
    """X along the bend from its left end, Y away from the bend."""
    long, tall = SHELF_HALF - FRONT_WALL_LEFT, FRONT_WALL - S
    return _round(_sheet([(0, 0), (long, 0), (long, tall), (0, tall)]), [(long, tall), (0, tall)], CORNER)


def _plate():
    """X, and Y measured down from the start of the shelf's bend."""
    top, down = -CHEEK_FOLD_TOP - S, -PLATE_END - S
    half = [(NECK_HALF, 0), (NECK_HALF, top), (PLATE_HALF, top), (PLATE_HALF, down)]
    plate = _sheet(half + [(-x, y) for x, y in reversed(half)])
    plate = _round(plate, [(k * NECK_HALF, top) for k in (-1, 1)], RELIEF_R)
    for z in SCREWS:
        slot = cq.Workplane("XY").center(-SHIFT, -z - S).slot2D(SLOT_W + 2 * SLOT_TRAVEL, SLOT_W, 90).extrude(T)
        plate = plate.cut(slot)
    x, z = EARTH_HOLE
    return plate.cut(cq.Workplane("XY").center(x - SHIFT, -z - S).circle(EARTH_DIAMETER / 2).extrude(T))


def _cheek():
    """The right cheek. X is distance from the start of its flat part, Y = -Z."""
    deep = CHEEK_DEPTH - S
    lip = -LIP_TAN - S  # the lip's bend starts here
    down, fold = -PLATE_END, -CHEEK_FOLD_TOP
    gap = -LIP_BOTTOM
    points = [
        (0, down),
        (0, fold),
        (lip + BA / 2 + RELIEF, fold),
        (lip + BA / 2 + RELIEF, gap),
        (lip, gap),
        (lip, -CHEEK_TOP),
        (deep, -CHEEK_TOP),
        (deep, -LIP_BOTTOM + 8),
        (CHEEK_NARROW - S, fold),
        (CHEEK_END - S, down),
    ]
    relief = [(lip + BA / 2 + RELIEF, fold), (lip + BA / 2 + RELIEF, gap)]
    cheek = _round(_sheet(points), relief, RELIEF_R)
    cheek = _round(cheek, [(deep, -CHEEK_TOP), (CHEEK_END - S, down)], CORNER)
    c = SLOT_CLEAR
    for a, b in TABS:
        slot = cq.Workplane("XY").center(-(a + b) / 2 - S, T / 2).rect(b - a + 2 * c, T + 2 * c).extrude(T)
        cheek = cheek.cut(slot.edges("|Z").fillet(0.5))
    return cheek


def _lip():
    """X along the bend from its lower end, Y away from it."""
    long, wide = CHEEK_TOP - LIP_BOTTOM, LIP - S
    return _round(_sheet([(0, 0), (long, 0), (long, wide), (0, wide)]), [(long, wide), (0, wide)], CORNER)


def _strip(length):
    return cq.Workplane("XY").box(length, BA, T, centered=False)


def _bend(length):
    """A 90 degree bend. X along it, Y away, starting at Z = 0..T and turning up."""
    ring = cq.Workplane("YZ", origin=(0, 0, S)).circle(S).circle(R).extrude(length)
    return ring.intersect(cq.Workplane("XY").box(length, S, S, centered=False))


def lower():
    """The lower bracket, folded."""
    wall = SHELF_HALF - FRONT_WALL_LEFT
    fold = CHEEK_FOLD_TOP - PLATE_END
    solids = [
        _shelf().translate((0, 0, -T)),
        _place(_bend(wall), (SHELF_HALF, FRONT_TAN, -T), (-1, 0, 0), (0, 0, 1)),
        _place(_front_wall(), (FRONT_WALL_LEFT, FRONT, S - T), (1, 0, 0), (0, -1, 0)),
        _place(_bend(2 * NECK_HALF), (NECK_HALF, -S, 0), (-1, 0, 0), (0, 0, -1)),
        _place(_plate(), (0, -T, -S), (1, 0, 0), (0, 1, 0)),
    ]
    # The right cheek and its lip. The left pair is its mirror image.
    x = IN_WIDTH / 2
    cheek = _place(_cheek(), (x, -S, 0), (0, -1, 0), (1, 0, 0))
    bend = _place(_bend(fold), (PLATE_HALF, 0, CHEEK_FOLD_TOP), (0, 0, -1), (0, -1, 0))
    lip_bend = _place(_bend(CHEEK_TOP - LIP_BOTTOM), (x + T, LIP_TAN, LIP_BOTTOM), (0, 0, 1), (-1, 0, 0))
    lip = _place(_lip(), (x - R, REAR + T, LIP_BOTTOM), (0, 0, 1), (0, -1, 0))
    for solid in (bend, cheek, lip_bend, lip):
        solids += [solid, solid.mirror("YZ")]
    return _join(solids).translate((SHIFT, 0, 0))


def upper():
    return lower().mirror("XY")


def flat():
    """The flat pattern of the lower bracket, shelf's top face showing, and its bends."""
    wall = SHELF_HALF - FRONT_WALL_LEFT
    low, high = -CHEEK_FOLD_TOP - S, -PLATE_END - S
    top = -S + BA  # Y of the plate's upper end
    solids = [
        _shelf(),
        _place(_strip(wall), (SHELF_HALF, FRONT_TAN, 0), (-1, 0, 0), (0, 0, 1)),
        _front_wall().mirror("XZ").translate((FRONT_WALL_LEFT, FRONT_TAN - BA, 0)),
        _strip(2 * NECK_HALF).translate((-NECK_HALF, -S, 0)),
        _plate().translate((0, top, 0)),
    ]
    x = PLATE_HALF + BA  # where the right cheek's flat part starts
    lip_x = x - LIP_TAN - S
    long = CHEEK_TOP - LIP_BOTTOM
    right = [
        cq.Workplane("XY").box(BA, high - low, T, centered=False).translate((PLATE_HALF, top + low, 0)),
        _cheek().translate((x, top - S, 0)),
        _place(_strip(long), (lip_x, top - S - CHEEK_TOP, 0), (0, 1, 0), (0, 0, 1)),
        _place(_lip(), (lip_x - BA, top - S - CHEEK_TOP, 0), (0, 1, 0), (0, 0, 1)),
    ]
    for solid in right:
        solids += [solid, solid.mirror("YZ")]
    line = -S + BA / 2
    bends = [
        Bend("front wall", "UP", (FRONT_WALL_LEFT, FRONT_LINE), (SHELF_HALF, FRONT_LINE)),
        Bend("shelf to plate", "DOWN", (-NECK_HALF, line), (NECK_HALF, line)),
    ]
    for side, k in SIDES.items():
        at = k * (lip_x - BA / 2)
        bends.append(Bend(f"{side} lip", "DOWN", (at, top - S - CHEEK_TOP), (at, top - S - LIP_BOTTOM)))
        at = k * (PLATE_HALF + BA / 2)
        bends.append(Bend(f"{side} cheek", "DOWN", (at, top + low), (at, top + high)))
    return _join(solids), bends
