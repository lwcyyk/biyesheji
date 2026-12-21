from pathlib import Path
import hashlib
import json

root = Path(__file__).resolve().parent
files = json.loads((root / 'manifest.json').read_bytes())
for name, expected in files.items():
    path = root / name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise SystemExit(f'Integrity check failed: {name}')
print(f'Checked {len(files)} files.')
