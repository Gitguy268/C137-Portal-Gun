"""Lay every STL flat on the print bed and arrange 3MF plates, one filament each."""

import json
from pathlib import Path
from math import pi
import trimesh

BED, MARGIN, GAP = 220, 5, 6
# The front details are modelled standing up and the grip hanging down.
FRONT = trimesh.transformations.rotation_matrix(pi / 2, [0, 1, 0])
FLIP = trimesh.transformations.rotation_matrix(pi, [1, 0, 0])
TURN = trimesh.transformations.rotation_matrix(pi / 2, [0, 0, 1])
STAND = {"03": [FRONT], "04": [FRONT], "05": [FRONT], "06": [FLIP, TURN]}
# Plate name, filament density in g/cm³, then rows of part numbers from the front of the bed.
PLATES = {
    "Plate-1-grey": (1.24, [["01", "06"]]),
    "Plate-2-grey": (1.24, [["02", "09"], ["07", "08"]]),
    "Plate-3-charcoal": (1.24, [["03"], ["04"]]),
    "Plate-4-green": (1.27, [["10", "05"]]),
    "Plate-5-frosted": (1.27, [["11"]]),
}

out = Path("models/print")
out.mkdir(exist_ok=True)
parts = {}
for file in sorted(Path("models/stl").glob("[0-9]*.stl")):
    mesh = trimesh.load(file)
    for turn in STAND.get(file.name[:2], []):
        mesh.apply_transform(turn)
    mesh.apply_translation(-mesh.bounds[0])
    mesh.export(out / f"{file.stem}-print.stl")
    parts[file.stem] = mesh

grams = {}
for plate, (density, rows) in PLATES.items():
    scene, y = trimesh.Scene(), MARGIN
    for row in rows:
        x, depth = MARGIN, 0
        for name in [n for number in row for n in parts if n.startswith(number)]:
            mesh = parts[name].copy()
            mesh.apply_translation([x, y, 0])
            scene.add_geometry(mesh, node_name=name, geom_name=name)
            colour = plate.split("-")[-1]
            grams[colour] = grams.get(colour, 0) + mesh.volume / 1000 * density
            x += mesh.extents[0] + GAP
            depth = max(depth, mesh.extents[1])
        y += depth + GAP
    assert (scene.bounds[1][:2] <= BED - MARGIN).all(), (plate, scene.bounds)
    scene.export(out / f"{plate}.3mf")
# Solid weight, so an upper limit: normal infill uses less.
Path("docs/scripts/filament.json").write_text(
    json.dumps({colour: round(g) for colour, g in grams.items()})
)
