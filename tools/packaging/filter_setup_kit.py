#!/usr/bin/env python3
"""Remove fixture memory cards and save states from new kits; preserve every other file byte-for-byte."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import tempfile
import zipfile

DATA_SUFFIXES = ('.mcd', '.mcr', '.psxstate')

def normalized(name):
    path = PurePosixPath(name.replace('\\', '/'))
    if path.is_absolute() or '..' in path.parts:
        raise ValueError('Unsafe archive path: ' + name)
    return str(path).lower().rstrip('/')

def is_test_data(name):
    return normalized(name).endswith(DATA_SUFFIXES)

def audit(archive):
    with zipfile.ZipFile(archive) as source:
        bad = [row.filename for row in source.infolist() if is_test_data(row.filename)]
    if bad:
        raise ValueError('Memory-card or save-state data: ' + ', '.join(bad[:8]))

def filter_kit(archive, stage=None):
    archive = Path(archive)
    with zipfile.ZipFile(archive) as source:
        rows = source.infolist()
        names = [row.filename for row in rows]
        if len(set(names)) != len(names):
            raise ValueError('Duplicate archive entry')
        kept = [row for row in rows if not is_test_data(row.filename)]
        removed = [row.filename for row in rows if is_test_data(row.filename)]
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
                raise ValueError('A non-data file changed while packaging')
            source.close()  # Windows cannot replace an archive while its original handle is open.
            temporary.replace(archive)
        finally:
            temporary.unlink(missing_ok=True)
    if stage is not None:
        stage = Path(stage).resolve()
        if not stage.name.startswith('stage-setup-'):
            raise ValueError('Not a setup stage directory')
        for path in stage.rglob('*'):
            if (path.is_file() or path.is_symlink()) and is_test_data(str(path.relative_to(stage))):
                path.unlink()
    audit(archive)
    return len(removed)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--stage', type=Path)
    args = parser.parse_args()
    removed = filter_kit(args.archive, args.stage)
    print(f'Kit guard: removed {removed} card/state data entries; all other files unchanged')

if __name__ == '__main__':
    main()
