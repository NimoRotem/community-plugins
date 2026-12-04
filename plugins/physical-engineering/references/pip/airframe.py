"""Pip, a 65 mm quad layout. Dimensions in mm, front along −Y, up along Z."""

import argparse
import json
from collections import Counter
from copy import deepcopy
from math import atan2, cos, degrees, radians, sin, sqrt
from pathlib import Path

import build123d as b

OFFSET = 65 / sqrt(8)
ROTORS = {
    f"{end}_{side}": [sx * OFFSET, sy * OFFSET, 13.5]
    for end, sy in (("front", -1), ("rear", 1))
    for side, sx in (("left", -1), ("right", 1))
}
PARKED_DEG = {"front_left": 18, "front_right": 69, "rear_left": 41, "rear_right": 9}
# Front of the exported substrate in each layout. Negative Y points toward the nose.
FIRST_Y = -17
FINAL_Y = -7
FACE_Z = 16.4
MINT, ORANGE, NAVY = "#46C6B5", "#FF9144", "#14243E"
IVORY, GOLD, STEEL = "#FFF2CC", "#FFC34E", "#91ABB5"


def named(shape, label, color):
    shape.label, shape.color = label, color
    return shape


def cyl(x, y, lo, hi, r):
    return b.Solid.make_cylinder(r, hi - lo, b.Plane(origin=(x, y, lo)))


def box(x, y, z, w, d, h, radius=0):
    raw = b.Box(w, d, h)
    if radius:
        raw = b.fillet(raw.edges(), radius)
    return b.Pos(x, y, z) * raw


def deck(w, d, radius, lo, hi):
    return b.Pos(Z=lo) * b.extrude(b.RectangleRounded(w, d, radius), amount=hi - lo)


def panel(width, height, radius, front, back):
    return (
        b.Pos(0, 0, FACE_Z) * b.Rot(X=90) * deck(width, height, radius, -back, -front)
    )


def rotor_station():
    """Motor seat with a center opening, three screw holes and three rising webs."""
    rim = cyl(0, 0, 9.6, 16, 17.75) - cyl(0, 0, 9, 17, 16.65)
    rim = b.fillet(rim.edges(), 0.38)
    web = b.Plane.XZ * b.Polygon(
        (4, 0), (6, 0), (17.15, 9.7), (17.15, 10.95), (5.5, 1.5), (4, 1.5), align=None
    )
    spoke = b.extrude(web, amount=0.74, both=True)
    angles = (0, 120, 240)
    seat = cyl(0, 0, 0, 1.5, 5)
    ring = seat.fuse(rim, *(b.Rot(Z=a) * spoke for a in angles))
    holes = [b.Rot(Z=a) * cyl(3.3, 0, -1, 2, 0.78) for a in angles]
    return ring.cut(cyl(0, 0, -1, 2, 1.8), *holes)


def airframe():
    # Open deck with two under-slung cell loops and locating holes for the hood.
    parts = [deck(27, 23, 4, 0, 1.5) - deck(18, 15, 2, -1, 2)]
    for y in (-8, 8):
        loop = box(0, y, -3.5, 13.6, 2.4, 9.4, 0.8)
        parts.append(loop - box(0, y, -3.6, 11.5, 4, 7.2, 0.4))
    station = rotor_station()
    for x, y, _ in ROTORS.values():
        angle = degrees(atan2(y, x))
        parts.extend(
            [
                b.Pos(x, y) * b.Rot(Z=angle) * station,
                b.Rot(Z=angle) * box(21.75, 0, 0.75, 20.5, 3.5, 1.5, 0.45),
            ]
        )
    sockets = [cyl(s * 11.55, 0, -1, 2, 1) for s in (-1, 1)]
    return named(parts[0].fuse(*parts[1:]).cut(*sockets).clean(), "frame", MINT)


def hood():
    """Feed the PCB from the rear against the lip. Bond at the sides and pins."""
    y = FINAL_Y
    shell = panel(23.6, 13.8, 4.0, y - 1.1, y + 13)
    shell = b.fillet(shell.edges().filter_by(b.Axis.Y, reverse=True), 0.85)
    features = []
    for side in (-1, 1):
        x = side * 11.55
        features += [cyl(x, 0, 1.5, 15.8, 1.55), cyl(x, 0, 0.1, 1.6, 0.85)]
        # Rounded ears on the top of the shell.
        ear = b.Solid.make_cone(2.7, 0.82, 4.8)
        ear = ear.fuse(b.Pos(Z=4.8) * b.Sphere(0.82))
        features.append(
            b.Pos(side * 7.35, 0.4, FACE_Z + 5.8) * b.Rot(Y=side * 12) * ear
        )
    aperture = panel(18.8, 8.65, 2.3, y - 2, y + 1)
    pocket = panel(20.4, 10.4, 2.1, y, y + 14)
    return named(shell.fuse(*features).cut(aperture, pocket).clean(), "hood", ORANGE)


def propeller():
    """Loft twisted, swept sections. Mirroring reverses pitch without changing the envelope."""
    sections = []
    for r, sweep, chord, twist, thickness in (
        (1, 0, 1.7, 37, 0.78),
        (3, 0.1, 3.6, 32, 0.81),
        (6, 0.2, 5.1, 25, 0.69),
        (10, -0.3, 6, 20, 0.55),
        (13, -1.4, 5, 15, 0.46),
        (14.6, -2.3, 2.9, 12, 0.35),
        (15.18, -2.55, 0.35, 11, 0.18),
    ):
        t = radians(twist)
        plane = b.Plane(
            origin=(r, sweep, 0), x_dir=(0, cos(t), sin(t)), z_dir=(1, 0, 0)
        )
        sections.append(b.Wire.make_ellipse(chord / 2, thickness / 2, plane))
    blade = b.Solid.make_loft(sections)
    hub = cyl(0, 0, -1.7, 1.7, 1.8)
    hub = b.fillet(hub.edges(), 0.38)
    rotor = hub.fuse(*(b.Rot(Z=a) * blade for a in (0, 120, 240)))
    return named(rotor - cyl(0, 0, -2, 2, 0.5), "prop", IVORY)


def motor():
    # Simplified outrunner envelope with a vented bell and 1 mm shaft.
    base = cyl(0, 0, 1.5, 4.2, 4.4)
    holes = [b.Rot(Z=a) * cyl(3.3, 0, 1, 3.7, 0.7) for a in (0, 120, 240)]
    bell = cyl(0, 0, 6.1, 11.6, 4.55)
    bell = b.fillet(bell.edges(), 0.7)
    vents = [b.Rot(Z=a) * cyl(2.85, 0, 6, 12, 0.76) for a in range(0, 360, 60)]
    return b.Compound(
        label="motor",
        children=[
            named(base.cut(*holes), "base", NAVY),
            named(cyl(0, 0, 4.2, 6.1, 3.8), "windings", "#CA6633"),
            named(bell.cut(*vents), "bell", NAVY),
            named(cyl(0, 0, 11.6, 15.25, 0.5), "shaft", STEEL),
        ],
    )


def stack():
    # Trial space allocations for purchased hardware. No wiring or fasteners.
    parts = [
        named(deck(19.6, 19, 2, 3, 4), "controller_outline", "#244559"),
        named(box(0, 0, 5.4, 15, 14, 2.8, 0.55), "component_space", NAVY),
        named(box(0, 0, -3.5, 11, 40, 7, 0.9), "cell", "#344255"),
    ]
    for i, y in enumerate((-8.5, 8.5), 1):
        parts.append(named(box(0, y, 2.25, 14, 1.8, 1.5, 0.12), f"foam_{i}", STEEL))
    return b.Compound(label="flight_stack", children=parts)


def smile(front_z):
    """Front silk artwork for display only, excluded from fit measurements."""
    z = front_z + 0.16
    arc = b.Edge.make_three_point_arc((8.5, 3.2, z), (10, 2.45, z), (11.5, 3.2, z))
    stroke = b.Wire.make_circle(
        0.16, b.Plane(origin=arc.start_point(), z_dir=arc.tangent_at(0))
    )
    ink = b.Solid.sweep(stroke, arc)
    return named(
        ink.fuse(
            *(b.Pos(p) * b.Sphere(0.16) for p in (arc.start_point(), arc.end_point()))
        ),
        "smile_silkscreen",
        IVORY,
    )


def build(board_path, out):
    out.mkdir(parents=True)
    board = b.import_step(board_path)
    colors = {"eyes_PCB": NAVY, "LED_D3_0mm": GOLD, "R_0603_1608Metric": IVORY}
    expected = {"eyes_PCB": 1, "LED_D3_0mm": 2, "R_0603_1608Metric": 2}
    if Counter(part.label for part in board.children) != expected:
        raise ValueError(
            "Expected Pip’s substrate, both LEDs and both resistors in the KiCad STEP"
        )
    board.label = "eyes"
    substrate = next(part for part in board.children if part.label == "eyes_PCB")
    for part in board.children:
        part.color = colors[part.label]
        if part is not substrate:
            # In eyes.py, D1 and R1 sit on the left and D2 and R2 on the right.
            kind = "D" if part.label.startswith("LED") else "R"
            side = 1 if part.bounding_box().center().X < 10 else 2
            part.label = f"{kind}{side}_{part.label}"
    # Seat the exposed substrate face. KiCad omits some layers of the nominal 1.6 mm stack.
    front_z = substrate.bounding_box().max.Z

    def origin(y):
        return [-10, y + front_z, FACE_Z - 5]

    def pose(y):
        return b.Pos(*origin(y)) * b.Rot(X=90)

    face, first = pose(FINAL_Y) * board, pose(FIRST_Y) * board
    frame, helmet, flight, prop = airframe(), hood(), stack(), propeller()
    components = {
        "frame": frame,
        "hood": helmet,
        "flight-stack": flight,
        "face": face,
        "face-first": first,
        "prop": prop,
    }
    for label, shape in components.items():
        if not shape.is_valid or not b.export_step(shape, out / f"{label}.step"):
            raise ValueError(f"Invalid or unwritable {label}")
    for label, shape in (("frame", frame), ("hood", helmet)):
        bounds = shape.bounding_box()
        flat = b.Pos(-bounds.center().X, -bounds.center().Y, -bounds.min.Z) * shape
        if len(flat.solids()) != 1:
            raise ValueError(f"Expected one printable solid for {label}")
        mesh = b.Mesher()
        mesh.add_shape(flat, linear_deflection=0.015, angular_deflection=0.12)
        if not mesh.meshes[0].IsManifoldAndOriented():
            raise ValueError(f"Open or misoriented mesh for {label}")
        mesh.write(out / f"{label}.stl")
    parts = [frame, helmet, flight, face]
    for name, (x, y, z) in ROTORS.items():
        # Give each STEP occurrence its own shape so mirrored pairs keep distinct labels.
        blade = prop.mirror(b.Plane.XZ) if x * y < 0 else deepcopy(prop)
        motor_pose = b.Pos(x, y) * b.Rot(Z=degrees(atan2(y, x)))
        m = motor_pose * motor()
        m.label = "motor_" + name
        p = b.Pos(x, y, z) * b.Rot(Z=PARKED_DEG[name]) * blade
        parts.extend((m, named(p, "prop_" + name, IVORY)))
    assembly = b.Compound(label="Pip", children=parts)
    if not b.export_step(assembly, out / "assembly.step"):
        raise ValueError("Assembly export failed")
    # Adding children rebuilds a compound in its local coordinates. Restore the pose.
    face.children = [*face.children, smile(front_z)]
    face.location = pose(FINAL_Y)
    if not b.export_gltf(
        assembly,
        out / "assembly.glb",
        binary=True,
        linear_deflection=0.035,
        angular_deflection=0.15,
    ):
        raise ValueError("Preview export failed")
    poses = {
        "rotors_mm": ROTORS,
        "front_left_deg": PARKED_DEG["front_left"],
        "sweep_radius_mm": 15.5,
        "face_first_mm": origin(FIRST_Y),
        "face_final_mm": origin(FINAL_Y),
        "face_rotation_deg": [90, 0, 0],
    }
    (out / "poses.json").write_text(json.dumps(poses, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board_step", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    build(args.board_step, args.out)
