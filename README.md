# AP6003A rear rack mount

[Open the 3D viewer](https://pdu.mxioi.uk/)

Two brackets that hold an APC AP6003A PDU upright on the rear rail of a 19-inch rack, one at each end. They use standard rack holes and need no drilling in the PDU.

The current design is **folded 2 mm steel, and it is a draft**. A thicker printed version was fit tested on a rack first: the holes lined up and the PDU fitted. The folded shape has not been fit tested, load tested or checked by a fabricator yet, so please don't order from these files.

The web viewer in `docs/` shows the folded kit in a rack. You can spin it, take it apart step by step, and tap a part to see its name.

## Where things are

| Folder | What is in it |
|---|---|
| [`metal/`](metal/) | Folded steel brackets: drawing, STEP and DXF files, test print, strength figures and safety note |
| `print/` | The first, thicker printed version |
| `docs/` | The web viewer |

## Print a fit test

For the folded shape, print `metal/print/both-folded-test.stl` with the settings in [`metal/README.md`](metal/README.md#print-the-fit-test).

For the first printed version, open `print/both-brackets-pla.3mf` in Bambu Studio and set these by hand: PLA, 4 walls, 20% infill, 0.2 mm layers, supports on, backs flat on the plate. The STL and STEP files beside it are for other programs.

**A PLA print is only a fit test.** Keep the PDU unplugged from the mains, and don't leave it installed. PLA burns, and softens at about 55–60 °C.

## Change the design

The PDU, the rack and the printed version are sized in `cad/params.py`, and the steel brackets in `metal/params.py`. After a change:

```sh
pip install -r requirements.txt
python build.py            # rebuilds docs/models and print
python build_metal.py      # rebuilds metal/shop and metal/print
python -m pytest           # checks that the parts still fit
python -m http.server -d docs   # then open http://localhost:8000
```

`build.py` doesn't rebuild the 3MF. After a size change, slice the new STL files in its place.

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
