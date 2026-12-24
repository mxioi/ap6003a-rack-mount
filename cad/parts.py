"""The solids. Each function returns a CadQuery Workplane."""

import cadquery as cq

from .params import *

IN_W = PDU_WIDTH / 2 + GAP
OUT_W = IN_W + WALL
BACK = STANDOFF - GAP
FRONT = STANDOFF + PDU_DEPTH + GAP
NOSE = FRONT + LIP
WASHER = 1.6  # thickness of an M6 penny washer


def _xz(y, points, depth):
    """Outline in X, Z on the plane y = -y, grown towards the viewer."""
    return cq.Workplane("XZ", origin=(0, -y, 0)).polyline(points).close().extrude(depth)


def _yz(x, points, width):
    """Outline in Y, Z on the plane at x, grown to the right."""
    return cq.Workplane("YZ", origin=(x, 0, 0)).polyline(points).close().extrude(width)


def bracket():
    """The lower bracket. The PDU's end sits at Z = 0 and the PDU rises from there."""
    s = SHIFT
    left, right = min(s - OUT_W, -10), max(s + OUT_W, 10)
    body = _xz(0, [(left, -EAR_END), (right, -EAR_END), (right, REACH), (left, REACH)], BACK)

    # Cup sides that run down into gussets
    cheek = [(0, -EAR_END), (-BACK - 2, -EAR_END), (-NOSE, -WALL - 4), (-NOSE, REACH), (0, REACH)]
    body = body.union(_yz(s - OUT_W, cheek, WALL)).union(_yz(s + IN_W, cheek, WALL))

    # Ledge under the PDU's end, open in the middle and front for the power inlet
    bar = [(0, 0), (-BACK - LEDGE, 0), (-BACK - LEDGE, -WALL), (-BACK, -WALL - LEDGE), (0, -WALL - LEDGE)]
    body = body.union(_yz(s - OUT_W, bar, 2 * OUT_W))
    for k in (-1, 1):
        side = [
            (s + k * OUT_W, 0),
            (s + k * (IN_W - LEDGE), 0),
            (s + k * (IN_W - LEDGE), -WALL),
            (s + k * IN_W, -WALL - LEDGE),
            (s + k * OUT_W, -WALL - LEDGE),
        ]
        body = body.union(_xz(BACK - 1, side, NOSE - BACK + 1))
        lip = [
            (s + k * OUT_W, 10),
            (s + k * IN_W, 10),
            (s + k * IN_W, 15),
            (s + k * (IN_W - HOOK), 15 + HOOK),
            (s + k * (IN_W - HOOK), REACH),
            (s + k * OUT_W, REACH),
        ]
        body = body.union(_xz(FRONT, lip, LIP))

    # Rounded inside corners beside the screws
    for k in (-1, 1):
        body = body.edges(cq.selectors.NearestToPointSelector((s + k * IN_W, -BACK, -40))).fillet(ROOT_FILLET)

    slots = (
        cq.Workplane("XZ", origin=(0, 1, 0))
        .pushPoints([(0, -SCREW_1), (0, -SCREW_2)])
        .slot2D(SLOT_W + 2 * SLOT_TRAVEL, SLOT_W, 90)
        .extrude(BACK + 2)
    )
    return body.cut(slots)


def upper_bracket():
    return bracket().mirror("XY")


def outlet_heights():
    """Outlet centres, measured up from the PDU's lower end."""
    return [
        PDU_LENGTH - centre + (i - (count - 1) / 2) * OUTLET_PITCH
        for centre, count in OUTLET_BANKS
        for i in range(count)
    ]


def pdu():
    """The AP6003A, lower end at Z = 0, back at Y = 0, inlet at the top."""
    d = PDU_DEPTH
    body = cq.Workplane("XY").center(0, -d / 2).rect(PDU_WIDTH, d).extrude(PDU_LENGTH).edges("|Z").fillet(1.5)
    for centre, count in OUTLET_BANKS:
        bank = cq.Workplane("XZ", origin=(0, -d, PDU_LENGTH - centre)).rect(35, 100 if count == 4 else 76)
        body = body.union(bank.extrude(0.8))

    spots = [(0, z) for z in outlet_heights()]
    face = -(d + 0.8)
    outline = [(-13.5, -9.5), (13.5, -9.5), (13.5, 4), (8, 9.5), (-8, 9.5), (-13.5, 4)]

    def sockets(shape):
        tools = cq.Workplane("XY")
        for spot in spots:
            tools = tools.add(shape.translate((0, face, spot[1])))
        return tools.combine(clean=False)

    shell = cq.Workplane("XZ").polyline(outline).close().extrude(-12)
    core = cq.Workplane("XZ").polyline(outline).close().offset2D(-2.6).extrude(-12)
    body = body.cut(sockets(shell.cut(core)))
    pins = cq.Workplane("XZ").pushPoints([(0, 3), (7, -2), (-7, -2)]).rect(2.2, 5).extrude(-10)
    body = body.cut(sockets(pins))

    # C20 inlet
    top = cq.Workplane("XY", origin=(0, -d / 2, PDU_LENGTH))
    body = body.union(top.rect(36, 30).extrude(2))
    body = body.cut(cq.Workplane("XY", origin=(0, -d / 2, PDU_LENGTH + 2)).rect(30, 24).extrude(-18))
    blades = cq.Workplane("XY", origin=(0, -d / 2, PDU_LENGTH - 16))
    body = body.union(blades.pushPoints([(0, 3), (6.5, -4), (-6.5, -4)]).rect(2, 8).extrude(14))
    screw = cq.Workplane("XZ", origin=(-20, -d, PDU_LENGTH - 9)).circle(4).extrude(1.5)
    return body.union(screw)


def rack_screw(length=30):
    """M6. The head's underside is at Y = 0 and the shank points into the rack."""
    shank = cq.Workplane("XZ").circle(2.95).extrude(-length)
    head = cq.Workplane("XZ").circle(6).extrude(4).faces("<Y").edges().fillet(1.5)
    cross = cq.Workplane("XZ", origin=(0, -4, 0)).rect(6, 1.4).extrude(-2.2)
    cross = cross.union(cq.Workplane("XZ", origin=(0, -4, 0)).rect(1.4, 6).extrude(-2.2))
    return shank.union(head).cut(cross)


def washer():
    """M6 penny washer. Its far side is at Y = 0 and it grows towards the screw's head."""
    return cq.Workplane("XZ").circle(9).circle(3.2).extrude(WASHER)


def cage_nut():
    """Simplified M6 cage nut, sitting behind a 2 mm rail flange."""
    cage = cq.Workplane("XZ", origin=(0, 2, 0)).rect(12.5, 13.5).extrude(-1)
    cage = cage.union(cq.Workplane("XZ", origin=(0, 0.3, 0)).rect(9.2, 9.2).extrude(-7))
    return cage.cut(cq.Workplane("XZ", origin=(0, -1, 0)).circle(3).extrude(-20))


def power_plug():
    """A generic straight C19 connector with a stub of lead. Z = 0 is the PDU's inlet face."""
    body = cq.Workplane("XY", origin=(0, 0, -15)).rect(28, 22).extrude(15)
    body = body.union(cq.Workplane("XY").rect(31, 25).extrude(38).edges("|Z").fillet(4))
    relief = cq.Workplane("XY", origin=(0, 0, 38)).circle(8.5).workplane(offset=22).circle(5.5).loft()
    lead = cq.Workplane("XY", origin=(0, 0, 60)).circle(4.6).extrude(60)
    blades = cq.Workplane("XY", origin=(0, 0, -16)).pushPoints([(0, 3), (6.5, -4), (-6.5, -4)]).rect(2.6, 8.6).extrude(15)
    return body.cut(blades).union(relief).union(lead)


def rail(units=RACK_UNITS):
    """A square-hole post. The hole column is at X = 0, its face at Y = 0, the web to the right."""
    tall = units * U
    body = cq.Workplane("XY").center(0.35, 1).rect(15.9, 2).extrude(tall)
    body = body.union(cq.Workplane("XY").center(7.3, 15.5).rect(2, 31).extrude(tall))
    spots = [(0, n * U + h) for n in range(units) for h in HOLES]
    holes = cq.Workplane("XZ", origin=(0, -1, 0)).pushPoints(spots).rect(9.5, 9.5).extrude(-3.5)
    return body.cut(holes)


def rack_frame(units=RACK_UNITS):
    """Top and bottom frames joining the four posts. X = 0 is the middle of the rack."""
    w, bar = HOLE_COLUMNS + 80, 30
    body = None
    for z in (-bar, units * U):
        ring = cq.Workplane("XY", origin=(0, RACK_DEPTH / 2, z)).rect(w, RACK_DEPTH + 40).rect(w - 2 * bar, RACK_DEPTH - 2 * bar + 40)
        body = ring.extrude(bar) if body is None else body.union(ring.extrude(bar))
    return body


def equipment(units):
    """A plain box standing in for rack gear. X = 0 is the middle, its rear at Y = 0."""
    body = cq.Workplane("XY").center(0, 255).rect(435, 510).extrude(units * U - 1.5).edges("|Y").chamfer(1.5)
    vents = cq.Workplane("XZ", origin=(-40, 0, units * U / 2)).rarray(11, 1, 24, 1).rect(5, units * U * 0.5).extrude(-3)
    return body.cut(vents)
