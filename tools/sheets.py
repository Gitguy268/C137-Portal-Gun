"""Generate vector drawings in physical millimetres from the exported Blender scene."""

from functools import cache
from pathlib import Path
from io import BytesIO
from html import escape
import json
import numpy as np
import shapely as sh
import trimesh
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPDF
from pypdf import PdfWriter

model = trimesh.load("models/glb/C137.glb")
parts = {}
for name in model.graph.nodes_geometry:
    matrix, geom = model.graph[name]
    mesh = model.geometry[geom].copy().apply_transform(matrix)
    parts[name] = np.round(mesh.triangles[:, :, [0, 2, 1]] * [1000, -1000, 1000], 4)


@cache
def outline(name, view):
    coords = parts[name][
        :,
        :,
        {
            "side": [0, 2],
            "front": [1, 2],
            "rear": [1, 2],
            "top": [0, 1],
            "base": [0, 1],
        }[view],
    ]
    triangles = sh.polygons(coords)
    return sh.union_all(triangles[sh.area(triangles) > 1e-6], grid_size=0.001).simplify(
        0.05
    )


ink = "#123444"
accent = "#047e79"
colors = [
    "",
    "d4e4e6",
    "eff7f7",
    "385368",
    "13354a",
    "a3ed49",
    "92adb9",
    "688695",
    "93b3bf",
    "92adb9",
    "bef3d4",
    "84c534",
]
titles = [
    "Assembly envelope",
    "Orthographic views",
    "Exploded assembly",
    "Shell and service cover",
    "Grip and supports",
    "Chamber stack",
    "Display and controls",
    "Component layout",
    "Light and sound",
    "Colour and finish",
    "Cover and face templates",
]
notes = [
    [
        "01 + 06 + 10   /   Assembled side elevation",
        "PLA shell, translucent PETG chamber",
        "Reconstructed envelope. Check before printing.",
    ],
    [
        "01   /   Align each view on its centre marks",
        "Grey PLA with three green lens inserts",
        "Front is the end with three circles.",
    ],
    [
        "01 tray   02 cover   03 face   04 rim   05 lens",
        "06 grip   07 + 08 seats   09 collar   10 dome   11 core",
        "PLA except translucent 05, 10 and 11. Gaps illustrative.",
    ],
    [
        "01   /   Tray floor 3 mm. Inside width 81 mm.",
        "02   /   Cover 3 mm. Window 26 x 50 mm.",
        "PLA. Use low-tack tape at the long seams.",
    ],
    [
        "06   /   Bond at x +53, y 0 on underside.",
        "07   /   Seat 22 x 45 x 14 at (+36, -3).",
        "08   /   Seat 31 x 23 x 19 at (-26, 0). PLA.",
    ],
    [
        "10   /   Clear green PETG. Wall 2 mm.",
        "11   /   Frosted core. Base diameter 41 mm.",
        "09   /   PLA collar. Bore 49 mm. Centre x -26.",
    ],
    [
        "E1   /   StickS3 K150. Screen faces up.",
        "Tap A for sound. Double tap for destination.",
        "Hold for volume. Triple tap for light. PLA cover.",
    ],
    [
        "07 + E1   /   USB end toward negative Y.",
        "08 + E2   /   RGB input faces the cable loop.",
        "Use 1 mm foam pads and a loose HY2.0 lead.",
    ],
    [
        "E1   /   Speaker and battery are internal.",
        "E2   /   U003 input only. Use keyed HY2.0-4P.",
        "5 V output enabled. Never feed power into Grove.",
    ],
    [
        "01 + 02   /   Satin grey on primed PLA.",
        "Mask bonding faces and all clear PETG.",
        "Keep paint away from the screen and ports.",
    ],
    [
        "02   /   Cut cover outline and two openings.",
        "03 + 05   /   Align three lenses at 26 mm pitch.",
        "Paper on 3 mm PLA cover stock. Print at actual size.",
    ],
]


def text(x, y, s, size=3.5, color=ink, anchor="start", bold=False, extra=""):
    out.append(
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Helvetica" font-size="{size}" font-weight="{"bold" if bold else "normal"}" fill="{color}" {extra}>{escape(str(s))}</text>'
    )


def line(x, y, a, b, color=accent, width=0.35, dash=""):
    out.append(
        f'<path d="M{x} {y}L{a} {b}" fill="none" stroke="{color}" stroke-width="{width}" {dash}/>'
    )


def cross(x, y):
    line(x - 3, y, x + 3, y)
    line(x, y - 3, x, y + 3)


def dim(x, y, v, scale=1):
    a = x + scale * v
    line(x, y, a, y)
    for p in (x, a):
        line(p - 1, y + 2, p + 1, y - 2)
    text((x + a) / 2, y - 2, f"{v:g} mm", 3.3, accent, "middle", True, f'data-mm="{v}"')


def draw(ids, x, y, k=1, view="side", wire=False):
    for id in ids.split():
        for name in sorted(parts, reverse=True):
            if name[:2] != id:
                continue
            shape = outline(name, view)
            for poly in sh.get_parts(shape):
                if poly.area < 0.01:
                    continue
                d = ""
                for ring in [poly.exterior, *poly.interiors]:
                    d += (
                        "M"
                        + " ".join(
                            f"{x + a * k:.3f},{y - b * k:.3f}" for a, b in ring.coords
                        )
                        + "Z"
                    )
                color = (
                    "#" + colors[int(id)]
                    if id.isdigit()
                    else "#294252"
                    if id == "E1"
                    else "#4fcaba"
                )
                if name.startswith("E1-Digit") or name == "E1-Key":
                    color = "#ff493e"
                stroke = ".11" if name.startswith("E1-Digit") else ".32"
                out.append(
                    f'<path d="{d}" fill="{"none" if wire else color}" fill-rule="evenodd" stroke="{ink}" stroke-width="{stroke}"/>'
                )


allparts = "06 01 02 03 04 05 10 11 09"


def sheet(n, letter=False):
    global out
    w, h = (279.4, 215.9) if letter else (297, 210)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}"><g transform="translate({(w - 297) / 2} {(h - 210) / 2})">'
    ]
    text(18, 19, f"BP-{n:02}", 6, accent, bold=True)
    text(48, 19, titles[n - 1], 6.6, bold=True)
    text(279, 18, "C-137    /    PROP LAB     +     REV 01", 3.4, ink, "end", True)
    line(18, 24, 279, 24, ink, 0.65)
    line(18, 170, 279, 170, ink, 0.65)
    annotations = []
    if n in (1, 10):
        draw(allparts, 125, 101, 0.64)
        dim(67.4, 161, 205, 0.64)
        if n == 1:
            for j, label in enumerate(
                ["LENGTH   205 mm", "WIDTH      88 mm", "HEIGHT   197 mm"]
            ):
                text(212, 67 + j * 11, label, 4, ink, bold=True)
            text(212, 108, "SCALE   0.64 : 1", 3.6, accent)
        else:
            for j, (label, c) in enumerate(
                zip(
                    [
                        "01   #E4E9E3",
                        "06   #97A7B0",
                        "03   #374454",
                        "05   #72FF19",
                        "10   #60FF27",
                    ],
                    [1, 6, 3, 5, 10],
                )
            ):
                line(
                    211,
                    58 + j * 16,
                    225,
                    58 + j * 16,
                    ["#e4e9e3", "#97a7b0", "#374454", "#72ff19", "#60ff27"][j],
                    7,
                )
                text(230, 59 + j * 16, label, 3.8)
        annotations = [
            (107, 52, "10", 64, 47),
            (120, 92, "01", 57, 99),
            (184, 133, "06", 212, 140),
        ]
    elif n == 2:
        for i, (view, x, y, label) in enumerate(
            [
                ("top", 83, 55, "TOP"),
                ("base", 83, 126, "BOTTOM"),
                ("side", 177, 94, "SIDE"),
                ("front", 252, 66, "FRONT"),
                ("rear", 252, 135, "REAR"),
            ]
        ):
            seq = [
                "06 01 02 03 04 05 09 10 E1",
                "10 01 02 03 04 05 01 06",
                allparts,
                "06 01 02 10 09 03 04 05",
                "10 09 02 01 06",
            ][i]
            draw(seq, x, y, 0.43 if i < 3 else 0.29, view)
            text(x, y + [26, 26, 48, 31, 31][i], label, 3, accent, "middle", True)
        dim(44.3, 164, 205, 0.43)
    elif n == 3:
        for ids, x, y in [
            ("06", 148, 117),
            ("01", 148, 108),
            ("02", 148, 95),
            ("03", 135, 108),
            ("04", 121, 108),
            ("05", 107, 108),
            ("07 08", 148, 94),
            ("09", 148, 49),
            ("10", 148, 88),
            ("11", 188, 87),
        ]:
            draw(ids, x, y, 0.46)
        for x, y, label in [
            (63, 114, "05"),
            (78, 114, "04"),
            (94, 114, "03"),
            (113, 114, "01"),
            (102, 80, "02"),
            (145, 91, "08"),
            (174, 91, "07"),
            (116, 32, "09"),
            (116, 54, "10"),
            (194, 47, "11"),
            (174, 146, "06"),
        ]:
            text(x, y, label, 3.4, accent, bold=True)
        dim(110, 162, 161, 0.46)
    elif n == 4:
        draw("01", 93, 92, 0.8, "top")
        draw("02", 221, 92, 0.74, "top")
        out.append(
            '<rect x="29.8" y="59.6" width="108.8" height="64.8" fill="none" stroke="#047e79" stroke-width=".5" stroke-dasharray="2 1"/>'
        )
        dim(26.6, 42, 161, 0.8)
        dim(159.58, 42, 147, 0.74)
        text(79, 142, "01   /   DASHED CAVITY", 4, ink, "middle", True)
        text(218, 142, "02   /   LIFT TO SERVICE", 4, ink, "middle", True)
    elif n == 5:
        draw("06", 22, 58)
        dim(58, 49, 79)
        draw("08 07", 213, 100, 1.2, "top")
        dim(163.2, 68, 31, 1.2)
        dim(243, 68, 22, 1.2)
        annotations = [
            (75, 58, "06", 42, 88),
            (182, 100, "08", 158, 131),
            (256, 104, "07", 240, 149),
        ]
    elif n == 6:
        draw("10", 93, 157, 1.1)
        draw("11", 181, 157, 1.1)
        draw("09", 254, 96, 1, "top")
        dim(38, 32, 48, 1.1)
        dim(129.85, 39, 41, 1.1)
        dim(201, 51, 54)
        for x, t in [
            (65, "10   /   74 HIGH"),
            (152, "11   /   63 HIGH"),
            (228, "09   /   8 HIGH"),
        ]:
            text(x, 143, t, 4, ink, "middle", True)
    elif n == 7:
        draw("E1", 30, 91, 2.1, "top")
        dim(80.4, 33, 24, 2.1)
        annotations = [(106, 88, "E1   LCD", 159, 72), (106, 131, "KEY A", 164, 134)]
        text(158, 104, "48 x 24 x 15 mm", 5, accent, bold=True)
        text(158, 111, "MANUFACTURER SIZE", 3)
    elif n == 8:
        draw("01 08 07 E2 E1", 158, 96, 1.3, "top")
        out.append(
            '<path d="M204.8 131 Q207 145 179 143 H92 Q70 143 70 111 V96 H103" stroke="#e1783a" stroke-width="2" fill="none"/>'
        )
        dim(104.05, 64, 32, 1.3)
        annotations = [
            (124, 96, "E2", 76, 73),
            (205, 96, "E1", 239, 77),
            (158, 143, "CABLE", 160, 161),
        ]
    elif n == 9:
        draw("E1", 18, 91, 1.6, "top")
        draw("E2", 270, 98, 1.6, "top")
        dim(56.4, 45, 24, 1.6)
        dim(202.8, 66, 32, 1.6)
        for i, (c, t) in enumerate(
            zip(
                ["#12202e", "#ce4238", "#cc8b0a", "#72969a"],
                [
                    "GND   /   BLACK",
                    "5 V   /   RED",
                    "G9    /   YELLOW    /    DIN",
                    "G10   /   WHITE   /   NC",
                ],
            )
        ):
            y = 76 + 15 * i
            line(96, y, 201, y, c, 0.8)
            text(148, y - 2, t, 3.4, ink, "middle", True)
        text(75, 149, "E1   STICKS3", 4, ink, "middle", True)
        text(228, 135, "E2   RGB INPUT", 4, ink, "middle", True)
    else:
        draw("02", 122, 98, 1, "top", True)
        draw("03 04 05", 235, 111, 1, "front", True)
        for x, y in [(96, 98), (158, 101), (209, 93.5), (235, 93.5), (261, 93.5)]:
            cross(x, y)
        dim(39, 44, 147)
        dim(194, 69, 82)
        dim(209, 121, 26)
        text(112, 155, "02   /   TOP", 4, ink, "middle", True)
        text(235, 137, "03   /   FRONT", 4, ink, "middle", True)
        text(235, 155, "1 : 1", 6, accent, "middle", True)
    out.append('<g class="annotation">')
    for x, y, t, a, b in annotations:
        cross(x, y)
        line(x, y, a, b)
        text(a, b - 2, t, 3.6, accent, "middle", True)
    for x, y in [(21, 30), (276, 30), (21, 164), (276, 164)]:
        cross(x, y)
    out.append("</g>")
    for i, t in enumerate(notes[n - 1]):
        text(18, 178 + 6.6 * i, t, 3.7, ink, bold=i == 0)
    text(279, 178, "100%   /   50 mm CHECK", 3.4, accent, "end", True)
    line(229, 190, 279, 190, ink, 0.45)
    for j in range(51):
        line(
            229 + j,
            190,
            229 + j,
            190 - (6 if j % 10 == 0 else 4 if j % 5 == 0 else 2),
            ink,
            0.25,
        )
    text(161, 179, "RECONSTRUCTED", 3.5, accent, bold=True)
    text(161, 186, "Except stated hardware", 3.3)
    text(161, 192, "Non-firing display prop", 3.3)
    svg = ("".join(out) + "</g></svg>").encode()
    stem = f"BP-{n:02}"
    base = Path("blueprints")
    file = base / "templates" / "Letter" if letter else base / "pdf" / stem
    (file if letter else base / "svg" / stem).with_suffix(".svg").write_bytes(svg)
    renderPDF.drawToFile(svg2rlg(BytesIO(svg)), str(file.with_suffix(".pdf")))


writer = PdfWriter()
for n in range(1, 12):
    sheet(n)
    writer.append(f"blueprints/pdf/BP-{n:02}.pdf")
writer.write("blueprints/pdf/C137.pdf")
sheet(11, True)
Path("blueprints/templates/A4.pdf").write_bytes(
    Path("blueprints/pdf/BP-11.pdf").read_bytes()
)
Path("docs/scripts/sheets.json").write_text(json.dumps(titles))
