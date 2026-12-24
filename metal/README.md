# Folded steel brackets (draft, revision A)

The printed brackets redesigned as 2 mm folded steel. **Not released for manufacture.** Nothing here has been made, load tested or checked by a fabricator or an electrician.

Each bracket is one piece with six folds. The PDU's end drops into a shallow tray. Tabs on the tray's shelf key into slots in the two side cheeks, so there is no welding. The upper bracket is the mirror image of the lower one.

| Folder | What is in it |
|---|---|
| `shop/` | Folded STEP files (these govern), flat DXF (reference only), two-page PDF drawing |
| `print/` | The same shapes as STL, for a plastic fit test |

Sizes are in `params.py`. After a change, run `python build_metal.py` and `python -m pytest`.

## What came from the printed prototype

- Kept: the screw heights, the 12 mm gap between the rail and the PDU, and the width of the pocket.
- The PDU sits 4 mm further left, seen from behind, so that the screw slots clear a fold.
- About 1.6 mm of play front to back after coating, against about 1 mm on the print. A square-ended PDU would otherwise ride up on the inside of the front fold. A thin adhesive rubber pad on the front wall takes up the play.
- The front wall holds only the last 16 mm of the PDU, below the first outlet and clear of the earth screw.

## Print the fit test

Open `print/both-folded-test.stl` in Bambu Studio and set these by hand:

- 0.2 mm layers, **5 walls**, any infill (the walls are only 2 mm thick, so they print solid)
- **Supports on, everywhere** (not "on build plate only")
- Leave the parts as they load, with the mounting plates flat on the bed

It fits an A1 mini. The plastic part is weaker than the thick prototype. Use it only for fit, with everything unplugged, and support the PDU by hand.

## Strength

Computer stress analysis (CalculiX, 2 mm steel, 140 MPa yield, screws clamped through 18 mm washers):

| Load on one bracket | Result |
|---|---|
| 8 kg downwards | Peak about 75 MPa, beside a tab |
| 100 N pulled outwards | Deflects about 0.25 mm; permanent strain under 0.1%, in tiny spots beside the tabs |
| 200 N pulled outwards, twice the design load | Deflects about 0.5 mm; largest permanent strain about 0.3% |

This assumes that the tabs bear in their slots. Before they do, the shelf moves up to about 0.6 mm. The PDU weighs 1.88 kg without leads. The loads are assumptions, and a real part should be load tested.

## Fixings

- 4 of M6 x 16 screws, with the cage nuts that suit the rack
- 4 of M6 **penny washers, 18 mm outside**. They matter: without them, stress round the screws roughly triples
- Tighten to the rack or cage nut maker's figure

## Measure before ordering

1. PDU top end: size and position of the raised rim round the power inlet. The opening is 38 x 32 mm.
2. Each end of the PDU to its nearest outlet. The front wall needs 16 mm, plus room for a plug.
3. Earth screw: distance from the left edge and from the end.
4. Rail: hole type, face width and thickness, and anything that sticks out more than 11 mm between the brackets.
5. The AP6003A's own mounting instructions. APC's manual for similar models says to use only the supplied brackets.
