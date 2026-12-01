"""A rebuilt assembly must match the delivered solids, not just their measurements."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import build123d as bd

PLUGIN = Path(__file__).resolve().parents[3] / 'plugins/physical-engineering'
sys.path.insert(0, str(PLUGIN / 'scripts'))
import compare_assembly


class AssemblyRebuildTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='assembly-rebuild-')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cli = [sys.executable, '-B', PLUGIN / 'scripts/engineering.py']

    def invoke(self, *args, ok=True):
        env = {**os.environ, 'PE_RUNTIME': os.environ.get('PE_RUNTIME', sys.prefix)}
        proc = subprocess.run(args, cwd=self.root, env=env, capture_output=True, text=True, timeout=240)
        self.assertEqual(proc.returncode, 0 if ok else 1, proc.stdout + proc.stderr)
        return json.loads(proc.stdout if ok else proc.stderr)

    def test_identical_dimensions_and_volume_do_not_hide_a_moved_hole(self):
        def write(name, offset):
            part = bd.Box(16, 12, 2) - bd.Pos(offset, 0, 0) * bd.Cylinder(1, 4)
            part.label = 'plate'
            sub = bd.Compound(children=[part], label='bracket')
            sub.location = bd.Pos(4, 5, 6)
            path = self.root / name
            bd.export_step(bd.Compound(children=[sub], label='assembly'), path)
            return path

        first = write('first.step', -3)
        same = write('same.step', -3)
        changed = write('changed.step', 3)
        self.assertEqual(compare_assembly.compare_file(first, same)['named_leaves'], 1)
        with self.assertRaisesRegex(ValueError, 'symmetric difference'):
            compare_assembly.compare_file(first, changed)

    def test_nested_component_exports_are_compared(self):
        original, rebuilt = self.root / 'first', self.root / 'second'
        name = 'components/subassembly/plate.step'
        for root, offset in ((original, -3), (rebuilt, 3)):
            (root / name).parent.mkdir(parents=True)
            stock = bd.Box(16, 12, 2)
            stock.label = 'stock'
            bd.export_step(stock, root / 'assembly.step')
            part = stock - bd.Pos(offset, 0, 0) * bd.Cylinder(1, 4)
            part.label = 'plate'
            bd.export_step(part, root / name)
        report = self.root / 'comparison.json'
        proc = subprocess.run([sys.executable, '-B', compare_assembly.__file__, rebuilt, original, report],
                              capture_output=True, text=True, timeout=120)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('Rebuilt STEP differs in plate.step', proc.stderr)
        self.assertFalse(report.exists())

    def test_rebuild_remeasures_baseline_before_accepting_it(self):
        baseline, rebuilt = self.root / 'baseline', self.root / 'rebuilt'
        self.invoke(*self.cli, 'assembly-build', PLUGIN / 'fixtures/sensor-enclosure', baseline)
        step = baseline / 'assembly.step'
        step.write_bytes(b'not a STEP')
        manifest = baseline / 'manifest.json'
        receipt = json.loads(manifest.read_text())
        receipt['sha256']['assembly.step'] = hashlib.sha256(step.read_bytes()).hexdigest()
        manifest.write_text(json.dumps(receipt))
        result = self.invoke('sh', baseline / 'rebuild.sh', rebuilt, ok=False)
        self.assertEqual(result['status'], 'refused')
        self.assertFalse(rebuilt.exists())

    def test_reserved_export_is_never_overwritten_by_the_receipt(self):
        design = shutil.copytree(PLUGIN / 'fixtures/sensor-enclosure', self.root / 'design')
        (design / 'geometry/build.py').write_text(
            'import sys\nfrom pathlib import Path\n(Path(sys.argv[1]) / "manifest.json").write_text("{}")\n')
        output = self.root / 'delivery'
        result = self.invoke(*self.cli, 'assembly-build', design, output, ok=False)
        self.assertIn('reserved handoff path: manifest.json', result['reason'])
        self.assertFalse(output.exists())
