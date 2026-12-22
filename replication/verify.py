"""Verify the contents of the original extracted distribution before rebuilding."""
from hashlib import sha256
from pathlib import Path

import sys
root = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
lines = (root / 'SHA256SUMS').read_text(encoding='utf-8').splitlines()
errors = []
for line in lines:
    digest, name = line.split('  ', 1)
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file() or sha256(path.read_bytes()).hexdigest() != digest:
        errors.append(name)
if errors:
    raise SystemExit("Missing or changed files\n" + "\n".join(errors))
print(f"Verified {len(lines)} files.")
