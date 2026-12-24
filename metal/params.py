"""Sizes for the folded sheet metal brackets, in millimetres, before coating.

Same axes as cad/params.py: X right, Y into the rack, Z up. Here Z = 0 is the
face the PDU's end sits on, and the lower bracket is described. The upper
bracket is its mirror image.
"""

from cad.params import EAR_END, PDU_DEPTH, PDU_WIDTH, SCREW_1, SCREW_2, STANDOFF

REVISION = "A"
MATERIAL = "Mild steel DC01 (EN 10130)"

T = 2.0  # sheet thickness
R = 2.0  # inside bend radius
K = 0.42  # the shop's own value replaces this
COAT = 0.08  # powder coat on each face, at most

# PDU centre, sideways from the hole column. The print used 20. This is 16, so
# that the screw slots stay clear of the left cheek's fold.
SHIFT = 16.0

# Space for the PDU. The print was 57.0 x 48.0 and had about 1 mm of play.
# Once both faces are coated this is 57.0 x 48.6. The extra depth stops the PDU's
# end from riding up on the inside radius of the front wall.
IN_WIDTH = PDU_WIDTH + 1.0 + 2 * COAT
IN_DEPTH = PDU_DEPTH + 1.6 + 2 * COAT
LEFT = SHIFT - IN_WIDTH / 2  # inside faces
RIGHT = SHIFT + IN_WIDTH / 2
REAR = -(STANDOFF - 0.6)
FRONT = REAR - IN_DEPTH

# Shelf under the PDU's end, with an upstand at the front
FRONT_WALL = 18.0  # outside height, from the shelf's underside
FRONT_WALL_LEFT = -10.0  # from the PDU's centre, to leave its earth screw clear
SHELF_GAP = 1.0  # shelf to cheek, each side
TABS = ((-50.0, -38.0), (-34.0, -25.5))  # Y ranges of the tabs that key the shelf into the cheeks
TAB_R = 0.9  # inside corners where each tab meets the shelf
SLOT_CLEAR = 0.6  # round each tab
WINDOW_HALF = 19.0  # opening for the power inlet
WINDOW_REAR = -19.6
WINDOW_FRONT = -51.8
WINDOW_RADIUS = 1.5

# Cheeks, folded from the mounting plate
CHEEK_DEPTH = 55.0  # outside, from the plate's rear face, level with the shelf
CHEEK_NARROW = 38.0  # the same, along the fold to the plate
CHEEK_TOP = 20.0  # above the shelf
CHEEK_FOLD_TOP = -12.0  # upper end of the fold to the plate
CHEEK_END = 21.0  # the same, at the lower end
LIP = 10.0  # outside length of the lip behind the PDU
LIP_BOTTOM = 4.0

# Mounting plate
PLATE_END = -EAR_END
SLOT_W = 6.8  # M6, opened for coating
SLOT_TRAVEL = 3.0
SCREWS = (-SCREW_1, -SCREW_2)
EARTH_HOLE = (17.0, -(SCREW_1 + SCREW_2) / 2)
EARTH_DIAMETER = 6.6  # masked, so not opened for coating

RELIEF = 4.0  # depth of each bend relief, from the bend line
RELIEF_R = 1.2  # its inside corners
CORNER = 2.0  # rounding on free outer corners
