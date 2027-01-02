#!/usr/bin/env python3
"""Exclude framework developer test suites from newly built setup kits; refuse other memory cards."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import shutil
import tempfile
import zipfile

TEST_TREES = ('psxrecomp/runtime/tests', 'psxrecomp/recompiler/tests',
              'psxrecomp/tools/tests', 'psxrecomp/tests')

def normalized(name):
    path = PurePosixPath(name.replace('\\', '/'))
    if path.is_absolute() or '..' in path.parts:
        raise ValueError('Unsafe archive path: ' + name)
    return str(path).lower().rstrip('/')

def is_test_tree(name):
    name = normalized(name)
    return any(name == root or name.startswith(root + '/') for root in TEST_TREES)

def audit(archive):
    with zipfile.ZipFile(archive) as source:
        bad = [row.filename for row in source.infolist()
               if is_test_tree(row.filename) or normalized(row.filename).endswith(('.mcd', '.mcr'))]
    if bad:
        raise ValueError('Forbidden developer tests or memory-card data: ' + ', '.join(bad[:8]))

def filter_kit(archive, stage=None):
    archive = Path(archive)
    with zipfile.ZipFile(archive) as source:
        rows = source.infolist()
        names = [row.filename for row in rows]
        if len(set(names)) != len(names):
            raise ValueError('Duplicate archive entry')
        kept = [row for row in rows if not is_test_tree(row.filename)]
        removed = [row.filename for row in rows if is_test_tree(row.filename)]
        unexpected = [row.filename for row in kept if normalized(row.filename).endswith(('.mcd', '.mcr'))]
        if unexpected:
            raise ValueError('Memory-card data outside excluded test tree: ' + ', '.join(unexpected))
        expected = {row.filename: hashlib.sha256(source.read(row)).hexdigest() for row in kept}
        with tempfile.NamedTemporaryFile(prefix='.clean-kit-', suffix='.zip', dir=archive.parent, delete=False) as handle:
            temporary = Path(handle.name)
        try:
            with zipfile.ZipFile(temporary, 'w') as destination:
                destination.comment = source.comment
                for row in kept:
                    destination.writestr(row, source.read(row))
            audit(temporary)
            with zipfile.ZipFile(temporary) as result:
                actual = {row.filename: hashlib.sha256(result.read(row)).hexdigest() for row in result.infolist()}
            if expected != actual:
                raise ValueError('A production payload changed while packaging')
            source.close()  # Windows cannot replace an archive while its original handle is open.
            temporary.replace(archive)
        finally:
            temporary.unlink(missing_ok=True)
    if stage is not None:
        stage = Path(stage).resolve()
        if not stage.name.startswith('stage-setup-'):
            raise ValueError('Not a setup stage directory')
        for root in TEST_TREES:
            tests = stage / root
            if tests.exists():
                if tests.is_symlink() or not tests.resolve().is_relative_to(stage):
                    raise ValueError('Developer test stage escapes its setup folder')
                shutil.rmtree(tests)
    audit(archive)
    return len(removed)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--stage', type=Path)
    args = parser.parse_args()
    removed = filter_kit(args.archive, args.stage)
    print(f'Kit guard: excluded {removed} developer-test entries; production payloads unchanged; no memory cards')

if __name__ == '__main__':
    main()
