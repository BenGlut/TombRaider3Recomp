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

    def test_all_four_developer_roots_excluded(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'kit.zip'
            roots = ('psxrecomp/runtime/tests', 'psxrecomp/recompiler/tests',
                     'psxrecomp/tools/tests', 'psxrecomp/tests')
            with zipfile.ZipFile(archive, 'w') as output:
                for root in roots: output.writestr(root + '/nested/case.txt', b'fabricated test marker')
                output.writestr('psxrecomp/runtime/src/main.cpp', b'production source marker')
            self.assertEqual(filter_kit(archive), 4)
            with zipfile.ZipFile(archive) as result:
                self.assertEqual(result.namelist(), ['psxrecomp/runtime/src/main.cpp'])

    def test_similar_production_path_prefixes_are_retained(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'kit.zip'
            keep = {'psxrecomp/runtime/tests_support/helper.h': b'production support marker',
                    'psxrecomp/tools/testing_helpers.py': b'production tool marker',
                    'psxrecomp/recompiler/tests_support/helper.h': b'production header marker'}
            with zipfile.ZipFile(archive, 'w') as output:
                for name, data in keep.items(): output.writestr(name, data)
            self.assertEqual(filter_kit(archive), 0)
            with zipfile.ZipFile(archive) as result:
                self.assertEqual({name: result.read(name) for name in result.namelist()}, keep)

    def test_cross_suite_orphan_inputs_removed_checker_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'kit.zip'
            checker = 'psxrecomp/cmake/check_test_registration.cmake'
            with zipfile.ZipFile(archive, 'w') as output:
                output.writestr('psxrecomp/runtime/tests/playtest_diagnostics/CMakeLists.txt', b'synthetic cross-suite registration')
                output.writestr('psxrecomp/tools/tests/test_playtest_telemetry_analysis.py', b'synthetic test marker')
                output.writestr('psxrecomp/tools/tests/test_replay_diagnostics.py', b'synthetic test marker')
                output.writestr(checker, b'production checker must remain unchanged')
            self.assertEqual(filter_kit(archive), 3)
            with zipfile.ZipFile(archive) as result:
                self.assertEqual(result.namelist(), [checker])
                self.assertEqual(result.read(checker), b'production checker must remain unchanged')

if __name__ == '__main__': unittest.main()
