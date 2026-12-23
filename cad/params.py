"""Every size in the design, in millimetres. Change one here, then run `python build.py`.

Axes, seen from behind the rack: X to the right, Y into the rack, Z up.
X = 0 is the rear rail's hole column and Y = 0 its rear face.
"""

U = 44.45  # one rack unit
HOLES = (6.35, 22.225, 38.1)  # EIA-310 hole heights within each unit
HOLE_COLUMNS = 465.1  # between the left and right hole columns

# APC AP6003A, from the maker's datasheet
PDU_LENGTH = 523.0
PDU_WIDTH = 56.0
PDU_DEPTH = 47.0
# Estimated from the product photo, so measure before relying on them
OUTLET_PITCH = 24.5
OUTLET_BANKS = ((112.5, 4), (227.8, 3), (345.0, 4), (459.5, 3))  # centre from inlet end, count

# Brackets
SHIFT = 20.0  # PDU centre, sideways from the hole column
STANDOFF = 12.0  # rail face to PDU back
WALL = 4.5
LIP = 5.0  # front lip thickness
GAP = 0.5  # clearance round the PDU
REACH = 50.0  # length of PDU held in each cup
HOOK = 6.0  # front lip width
LEDGE = 5.0  # width of the ledge the PDU's end sits on
SLOT_W = 6.5
SLOT_TRAVEL = 3.0  # each way
SCREW_1 = 19.49  # PDU end to the nearer screw
SCREW_2 = SCREW_1 + U
EAR_END = SCREW_2 + 9.5
ROOT_FILLET = 2.4

# Where the PDU's lower end sits, so that all four screws meet EIA-310 holes
PDU_BOTTOM = 2 * U + HOLES[1] + SCREW_1
PDU_TOP = PDU_BOTTOM + PDU_LENGTH
SCREW_HEIGHTS = (
    PDU_BOTTOM - SCREW_2,
    PDU_BOTTOM - SCREW_1,
    PDU_TOP + SCREW_1,
    PDU_TOP + SCREW_2,
)

# The rack drawn round it, for illustration only
RACK_UNITS = 24
RACK_BOTTOM = -7 * U
RACK_DEPTH = 600.0
