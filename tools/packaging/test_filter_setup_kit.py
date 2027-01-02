"""Synthetic data-only packaging checks; no game or captured card/state bytes."""
import hashlib
from pathlib import Path
import tempfile
import unittest
import warnings
import zipfile
from filter_setup_kit import audit, filter_kit

class KitGuardTests(unittest.TestCase):
    def test_all_non_data_including_developer_suites_retained(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'kit.zip'
            keep = {'Tomb_Raider_III': b'synthetic executable marker',
                    'psxrecomp/runtime/src/gpu.c': b'production source marker',
                    'psxrecomp/include/runtime.h': b'production header marker',
                    'psxrecomp/runtime/tests/CMakeLists.txt': b'test registration marker',
                    'psxrecomp/recompiler/tests/test_example.cpp': b'test source marker',
                    'psxrecomp/tools/tests/test_example.py': b'test source marker',
                    'psxrecomp/tests/README.md': b'test documentation marker'}
            with zipfile.ZipFile(archive, 'w') as output:
                for name, data in keep.items(): output.writestr(name, data)
                output.writestr('psxrecomp/runtime/tests/fixtures/card.mcd', b'fabricated bytes only')
            self.assertEqual(filter_kit(archive), 1)
            audit(archive)
            with zipfile.ZipFile(archive) as result:
                self.assertEqual({name: result.read(name) for name in result.namelist()}, keep)

    def test_data_suffixes_removed_globally_without_path_whitelist(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'kit.zip'
            with zipfile.ZipFile(archive, 'w') as output:
                output.writestr('unexpected/card.MCR', b'fabricated bytes only')
                output.writestr('other/card.MCD', b'fabricated bytes only')
                output.writestr('anywhere/slot.PSXSTATE', b'fabricated bytes only')
                output.writestr('keep/state_parser.py', b'production marker')
            self.assertEqual(filter_kit(archive), 3)
            audit(archive)
            with zipfile.ZipFile(archive) as result: self.assertEqual(result.namelist(), ['keep/state_parser.py'])

    def test_stage_removes_data_and_preserves_every_source(self):
        with tempfile.TemporaryDirectory() as folder:
            stage = Path(folder) / 'stage-setup-synthetic'
            tests = stage / 'psxrecomp/runtime/tests'; tests.mkdir(parents=True)
            source = tests / 'CMakeLists.txt'; source.write_text('registration marker')
            (tests / 'card.mcd').write_bytes(b'fabricated bytes only')
            (stage / 'outside.psxstate').write_bytes(b'fabricated bytes only')
            archive = Path(folder) / 'kit.zip'
            with zipfile.ZipFile(archive, 'w') as output: output.writestr('README.md', b'synthetic kit')
            filter_kit(archive, stage)
            self.assertEqual(source.read_text(), 'registration marker')
            self.assertFalse((tests / 'card.mcd').exists())
            self.assertFalse((stage / 'outside.psxstate').exists())

    def test_duplicate_entry_rejected_without_rewriting(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'kit.zip'
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', UserWarning)
                with zipfile.ZipFile(archive, 'w') as output:
                    output.writestr('same.txt', b'one'); output.writestr('same.txt', b'two')
            before = archive.read_bytes()
            with self.assertRaisesRegex(ValueError, 'Duplicate'): filter_kit(archive)
            self.assertEqual(archive.read_bytes(), before)

    def test_corrupt_non_data_payload_rejected_without_rewriting(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'kit.zip'; marker = b'unique uncompressed production marker'
            with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_STORED) as output: output.writestr('production.bin', marker)
            raw = bytearray(archive.read_bytes()); offset = raw.index(marker); raw[offset] ^= 1; archive.write_bytes(raw)
            before = hashlib.sha256(archive.read_bytes()).digest()
            with self.assertRaises(zipfile.BadZipFile): filter_kit(archive)
            self.assertEqual(hashlib.sha256(archive.read_bytes()).digest(), before)

    def test_cross_suite_registrations_and_checker_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            archive = Path(folder) / 'kit.zip'
            keep = {'psxrecomp/runtime/tests/playtest_diagnostics/CMakeLists.txt': b'cross-suite registration marker',
                    'psxrecomp/tools/tests/test_playtest_telemetry_analysis.py': b'test source marker',
                    'psxrecomp/tools/tests/test_replay_diagnostics.py': b'test source marker',
                    'psxrecomp/runtime/check_test_registration.cmake': b'unchanged production checker'}
            with zipfile.ZipFile(archive, 'w') as output:
                for name, data in keep.items(): output.writestr(name, data)
            self.assertEqual(filter_kit(archive), 0)
            with zipfile.ZipFile(archive) as result: self.assertEqual({name: result.read(name) for name in result.namelist()}, keep)

if __name__ == '__main__': unittest.main()
