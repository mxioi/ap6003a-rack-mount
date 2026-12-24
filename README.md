# AP6003A rear rack mount

[Open the 3D viewer](https://pdu.mxioi.uk/)

Two brackets that hold an APC AP6003A PDU upright on the rear rail of a 19-inch rack, one at each end. They use standard rack holes and need no drilling in the PDU.

The web viewer in `docs/` shows the kit in a rack. You can spin it, take it apart step by step, and tap a part to see its name.

## Print the prototype

Open `print/both-brackets-pla.3mf` in Bambu Studio. It holds both brackets, laid out to fit an A1 mini.

- PLA, 4 walls, 20% infill, 0.2 mm layers
- Supports on (only the front lips need them)
- Backs flat on the plate

The STL and STEP files in `print/` are for other slicers and CAD programs.

**The PLA version is only a fit test.** Keep the PDU unplugged from the mains, and don't leave it installed. PLA burns, and softens at about 55–60 °C.

## Change the design

Every size is in `cad/params.py`. After a change:

```sh
pip install -r requirements.txt
python build.py            # rebuilds docs/models and print
python -m pytest           # checks that the parts still fit
python -m http.server -d docs   # then open http://localhost:8000
```

`build.py` doesn't rebuild the 3MF. After a size change, slice the new STL files in its place.

## Folded steel version

A draft for a sheet metal shop is in [`metal/`](metal/), with its own drawing, test print and safety note.

## Put the viewer on GitHub Pages

In the repository, go to Settings > Pages. Choose "Deploy from a branch", then `main` and either `/ (root)` or `/docs`. From the root, `index.html` sends visitors on to `docs/`. On a free GitHub account, the repository has to be public first.

## What is measured and what is estimated

| | |
|---|---|
| PDU body, 523 × 56 × 47 mm, 1.88 kg | From APC's datasheet |
| Outlet, inlet and earth screw positions | Estimated from a product photo |
| Rail holes | EIA-310 spacing, in 44.45 mm units |
| Space needed | 670 mm of rail (just over 15U), 65 mm behind it plus plugs, and 45 mm beside it |
| Rack, equipment, cage nuts and power plug | Drawn for illustration |

This is an untested design and isn't certified to any electrical safety standard. Have a competent person check the final brackets, the installation and the earthing before use.

The viewer uses [three.js](https://threejs.org), under the MIT licence in `docs/vendor/three-LICENSE.txt`.
