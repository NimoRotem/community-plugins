"""Run the published Pip walkthrough from a blank folder through KiCad and CAD."""

import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import build123d as bd
import numpy as np

PLUGIN = Path(__file__).resolve().parents[3] / "plugins/physical-engineering"
sys.path.insert(0, str(PLUGIN / "scripts"))
try:
    import verify_assembly as verify
finally:
    sys.path.pop(0)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


@unittest.skipUnless(
    os.environ.get("PE_KICAD_CLI") and os.environ.get("PE_KICAD_PYTHON") and sys.platform == "darwin",
    "Requires the KiCad 9.0.2 macOS bundle",
)
class Pip(unittest.TestCase):
    def test_published_walkthrough(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plugin = shutil.copytree(PLUGIN, root / "installed plugin")
            installed = {p: digest(p) for p in plugin.rglob("*") if p.is_file()}
            guide = (plugin / "references/pip/README.md").read_text(encoding="utf-8")
            build = guide.split("## Build Pip\n", 1)[1].split("## What the measurements mean\n", 1)[0]
            blocks = re.findall(r"^```sh\n(.*?)^```$", build, re.MULTILINE | re.DOTALL)
            self.assertTrue(blocks)
            env = {
                **os.environ,
                "PE_PLUGIN": str(plugin),
                "PE_RUNTIME": os.environ.get("PE_RUNTIME", sys.prefix),
            }
            run = subprocess.run(
                ["sh", "-eu", "-c", "\n".join(blocks)],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
                timeout=600,
            )
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual({p: digest(p) for p in plugin.rglob("*") if p.is_file()}, installed)

            project = root / "pip"
            board, model = project / "board", project / "model"
            self.check_circuit(board)
            self.check_clearances(model, board / "release/board.step")
            self.check_models(model)
            self.check_viewer_and_parts(model)
            self.reject_missing_led(project)
            # A stale table must fail before the build writes any new geometry.
            with (board / "release/bom.csv").open("a") as stream:
                stream.write("\n")
            stale = subprocess.run(
                [sys.executable, "-B", "build.py", "board/release", "stale"],
                cwd=project,
                env=env,
                check=False,
                capture_output=True,
                text=True,
                timeout=90,
            )
            self.assertNotEqual(stale.returncode, 0)
            self.assertIn("bom.csv differs from the KiCad export", stale.stderr)
            self.assertFalse((project / "stale").exists())

    def check_circuit(self, board):
        for ext in ("pro", "sch", "pcb"):
            self.assertTrue((board / f"project/eyes.kicad_{ext}").is_file())
        wired = read(board / "wired/reports/manifest.json")
        self.assertEqual(
            wired["verified_pin_sets"],
            {
                "/V3V3": [["J1", "1"], ["R1", "1"], ["R2", "1"]],
                "/RETURN": [["D1", "1"], ["D2", "1"], ["J1", "2"]],
                "/LEFT": [["D1", "2"], ["R1", "2"]],
                "/RIGHT": [["D2", "2"], ["R2", "2"]],
            },
        )
        for net, count in (("left", 2), ("right", 1)):
            route = read(board / net / "reports/manifest.json")
            self.assertEqual(route["net"], "/" + net.upper())
            self.assertGreater(route["segments_added"], 0)
            self.assertEqual(route["drc_before"]["unconnected_items"], count)
            self.assertEqual(route["drc_after"]["unconnected_items"], count - 1)
        release = board / "release"
        manifest = read(release / "manifest.json")
        self.assertEqual(manifest["status"], "pass")
        self.assertEqual(manifest["checks"]["erc"]["violations"], 0)
        self.assertEqual(
            manifest["checks"]["drc"], {"violations": 0, "unconnected_items": 0, "schematic_parity": 0}
        )
        for name, key in (("bom.csv", "Reference"), ("placements.csv", "Ref")):
            self.assertCountEqual([row[key] for row in rows(release / name)], ["D1", "D2", "R1", "R2"])
        with ZipFile(release / "fabrication.zip") as plots:
            self.assertIsNone(plots.testzip())
            for suffix in (".drl", ".gbr"):
                self.assertTrue(any(name.endswith(suffix) for name in plots.namelist()), suffix)

    def check_clearances(self, model, board):
        report = read(model / "clearance.json")
        self.assertEqual(report["final_clearance"], "pass")
        self.assertEqual(report["board_sha256"], digest(board))
        self.assertEqual(report["export_manifest_sha256"], digest(board.parent / "manifest.json"))
        self.assertEqual(report["assembly_sha256"], digest(model / "assembly.step"))
        poses = read(model / "poses.json")
        # Check both placements against the populated KiCad export in its own coordinate system.
        source = bd.import_step(board)
        for name, origin in (("face-first", "face_first_mm"), ("face", "face_final_mm")):
            installed = bd.import_step(model / f"{name}.step")
            expected = bd.Pos(*poses[origin]) * bd.Rot(*poses["face_rotation_deg"]) * source
            np.testing.assert_allclose(verify.bounds(installed), verify.bounds(expected), atol=1e-5)
            self.assertAlmostEqual(installed.volume, source.volume, places=4)
        shift = np.subtract(poses["face_final_mm"], poses["face_first_mm"])
        np.testing.assert_allclose(shift, [0, 10, 0])
        rotors = poses["rotors_mm"]
        self.assertEqual(set(rotors), {"front_left", "front_right", "rear_left", "rear_right"})
        self.assertAlmostEqual(math.dist(rotors["front_left"], rotors["rear_right"]), 65)

        def fit(key, passed):
            measured = read(model / "checks" / key / "fit.json")
            for source in measured["inputs"].values():
                self.assertEqual(source["sha256"], digest(model / source["file"]))
            summary = measured["summary"]
            self.assertEqual(summary, report["checks"][key])
            self.assertEqual(summary["status"], "pass" if passed else "fail", key)
            self.assertEqual(summary["minimum_mm"], 0.5)
            self.assertEqual(summary["overlap_count"] == 0, passed, key)
            return measured

        parked = fit("parked", True)
        turned = fit("turned", False)
        self.assertEqual(parked["settings"]["rotate_deg"], [0, 0, 18])
        self.assertEqual(turned["settings"]["rotate_deg"], [0, 0, 36])
        self.assertEqual(parked["inputs"], turned["inputs"])
        self.assertAlmostEqual(parked["summary"]["measured_mm"], 1.26162, places=4)
        collision = bd.import_step(model / "checks/turned/interference.step")
        self.assertAlmostEqual(collision.volume, 0.342086, places=5)
        self.assertAlmostEqual(turned["summary"]["pairwise_overlap_mm3"], collision.volume, places=5)
        fit("face-first-frame", False)
        self.assertAlmostEqual(fit("face-frame", True)["summary"]["measured_mm"], 1.00806, places=4)
        for part in ("face-first", "face", "hood", "frame", "flight-stack"):
            for rotor, xyz in rotors.items():
                front = rotor.startswith("front")
                result = fit(f"{part}-{rotor}", not (part == "face-first" and front))
                settings = result["settings"]
                self.assertEqual(settings["translate_mm"], xyz)
                self.assertEqual(settings["sweep_radius_mm"], 15.5)
                self.assertEqual(settings["radial_play_mm"], 0.2)
                self.assertEqual(settings["axial_play_mm"], 0.2)
                if part == "frame":
                    self.assertAlmostEqual(result["summary"]["measured_mm"], 0.95, places=4)
                if part == "face" and front:
                    self.assertAlmostEqual(result["summary"]["measured_mm"], 3.06169, places=4)
                    self.assertIn("LED_D3", result["pairs"][0]["fixed"])

    def check_models(self, model):
        assembly = bd.import_step(model / "assembly.step")
        preview = verify.glb_bounds(model / "assembly.glb")
        for key, part, leaf in verify.nodes(assembly):
            if leaf:
                np.testing.assert_allclose(
                    preview.pop(key[1:]), verify.bounds(part), atol=0.15, err_msg=str(key)
                )
        # The front silkscreen follows the board in the exploded view. It has no STEP solid.
        self.assertEqual(set(preview), {("eyes", "smile_silkscreen")})

        def check(name, passed, actual, expected):
            self.assertTrue(passed, (name, actual, expected))

        for part in ("frame", "hood"):
            verify.check_print(model / f"{part}.stl", bd.import_step(model / f"{part}.step"), check)

    def check_viewer_and_parts(self, model):
        page = (model / "turn.html").read_text(encoding="utf-8")
        data, _ = json.JSONDecoder().raw_decode(page.split("const data = ", 1)[1])
        self.assertNotIn("<!-- solids -->", page)
        self.assertIn('href="viewer.html"', page)
        self.assertEqual((data["start"], data["shift"], data["limit"]), (18, 10, 0.5))
        samples = data["samples"]
        self.assertEqual(len(samples), 19)
        self.assertAlmostEqual(samples[0]["gap"], 1.26162, places=4)
        self.assertGreater(samples[4]["gap"], data["limit"])
        self.assertLess(samples[5]["gap"], data["limit"])
        self.assertGreater(samples[8]["gap"], 0)
        self.assertGreater(samples[9]["volume"], 0)
        self.assertAlmostEqual(samples[-1]["volume"], 0.342086, places=5)
        self.assertAlmostEqual(data["sweep"]["gap"], 3.06169, places=4)
        self.assertTrue((model / "preview.png").is_file())
        html = (model / "viewer.html").read_text(encoding="utf-8")
        asset, _ = json.JSONDecoder().raw_decode(html.split("const asset = ", 1)[1])
        self.assertEqual(asset["focus"], "eyes")
        camera = read(model / "checks/assembly.json")["display"]["camera"]
        self.assertAlmostEqual(asset["camera"]["yaw"], math.radians(camera["yaw_deg"]))
        self.assertAlmostEqual(asset["camera"]["pitch"], math.radians(camera["elevation_deg"]))
        self.assertEqual(asset["views"]["assembly"]["zoom"], camera["zoom"])
        groups = {g["name"]: g["explode"] for g in asset["groups"]}
        self.assertGreater(groups["hood"], groups["eyes"])
        parts = {row["ID"]: row for row in rows(model / "bom.csv")}
        for ref in ("M", "P"):
            self.assertEqual(parts[ref]["Qty"], "4")
        for ref, value in (("D1", "Amber"), ("D2", "Amber"), ("R1", "680R"), ("R2", "680R")):
            self.assertEqual(parts[ref]["Part"], value)
            self.assertEqual(parts[ref]["Source"], "face.step")
        with ZipFile(model / "bom.xlsx") as book:
            self.assertIsNone(book.testzip())
            self.assertIn("xl/worksheets/sheet2.xml", book.namelist())

    def reject_missing_led(self, project):
        # A board can export successfully even if a footprint's mechanical model is missing.
        board = bd.import_step(project / "board/release/board.step")
        missing = next(p for p in board.children if p.label.startswith("LED"))
        partial = bd.Compound(children=[p for p in board.children if p is not missing])
        self.assertTrue(bd.export_step(partial, project / "partial.step"))
        result = subprocess.run(
            [sys.executable, "-B", "airframe.py", "partial.step", "incomplete"],
            cwd=project,
            capture_output=True,
            text=True,
            check=False,
            timeout=90,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("both LEDs", result.stderr)
        self.assertFalse((project / "incomplete/assembly.step").exists())
