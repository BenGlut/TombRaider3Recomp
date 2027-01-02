"""Synthetic setup-kit exclusion and integrity checks; no game or captured memory-card bytes."""
import hashlib
from pathlib import Path
import tempfile
import unittest
import zipfile
from filter_setup_kit import audit, filter_kit

class KitGuardTests(unittest.TestCase):
    def test_entire_runtime_test_tree_excluded_and_production_unchanged(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'kit.zip'
            keep = {'Tomb_Raider_III': b'synthetic executable marker',
                    'psxrecomp/runtime/src/gpu.c': b'production source marker',
                    'psxrecomp/include/runtime.h': b'production header marker',
                    'tools/assets/tr3_hdpack.py': b'production tool marker'}
            with zipfile.ZipFile(archive, 'w') as output:
                for name, data in keep.items(): output.writestr(name, data)
                output.writestr('psxrecomp/runtime/tests/README.md', b'synthetic test documentation')
                output.writestr('psxrecomp/runtime/tests/test_example.c', b'synthetic test source')
                output.writestr('psxrecomp/runtime/tests/fixtures/card.mcd', b'fabricated bytes only')
            self.assertEqual(filter_kit(archive), 3)
            audit(archive)
            with zipfile.ZipFile(archive) as result:
                self.assertEqual({name: result.read(name) for name in result.namelist()}, keep)

    def test_memory_card_elsewhere_fails_without_rewriting(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'kit.zip'
            with zipfile.ZipFile(archive, 'w') as output:
                output.writestr('unexpected/card.mcr', b'fabricated bytes only')
            before = hashlib.sha256(archive.read_bytes()).digest()
            with self.assertRaisesRegex(ValueError, 'outside excluded test tree'): filter_kit(archive)
            self.assertEqual(hashlib.sha256(archive.read_bytes()).digest(), before)

    def test_private_stage_removes_only_test_tree(self):
        with tempfile.TemporaryDirectory() as folder:
            stage = Path(folder) / 'stage-setup-synthetic'
            tests = stage / 'psxrecomp/runtime/tests'; tests.mkdir(parents=True)
            (tests / 'test_example.c').write_text('synthetic test source')
            production = stage / 'psxrecomp/runtime/src/runtime.c'; production.parent.mkdir()
            production.write_text('production source marker')
            archive = Path(folder) / 'kit.zip'
            with zipfile.ZipFile(archive, 'w') as output: output.writestr('README.md', b'synthetic kit')
            filter_kit(archive, stage)
            self.assertFalse(tests.exists())
            self.assertEqual(production.read_text(), 'production source marker')

if __name__ == '__main__': unittest.main()
