"""Rebuild all outputs from a clean input copy. No provider credentials required."""
import argparse
import csv
import math
import shutil
import subprocess
import sys
from pathlib import Path

code = Path(__file__).resolve().parent


def compare_csv(reference, result):
    """Require exact keys, ordering and labels. Allow tiny numeric rounding differences."""
    def rows(path):
        with path.open(encoding='utf-8', newline='') as f:
            return list(csv.reader(f))
    for i, (expected, actual) in enumerate(zip(rows(reference), rows(result), strict=True), 1):
        for j, (a, b) in enumerate(zip(expected, actual, strict=True), 1):
            if a == b:
                continue
            try:
                if math.isclose(float(a), float(b), rel_tol=1e-10, abs_tol=1e-10):
                    continue
            except ValueError:
                pass
            raise ValueError(f"{reference.name} row {i} column {j}: expected {a!r}, saw {b!r}")


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, default=code,
                        help="Folder containing the extracted v1.4.0 archive (default: here).")
    parser.add_argument("--out", type=Path, help="New directory outside the package and code.")
    args = parser.parse_args()
    root = args.bundle.resolve()
    dest = (args.out or root.parent / "rebuilt").resolve()
    if dest.exists() or dest.is_relative_to(root) or dest.is_relative_to(code):
        parser.error("Choose a new output folder outside both source and input directories.")
    subprocess.run([sys.executable, "-B", str(code/"verify.py"), str(root)], check=True)
    dest.mkdir(parents=True, exist_ok=False)
    for folder in ("inputs", "errata"):
        shutil.copytree(root/folder, dest/folder, ignore=shutil.ignore_patterns("__pycache__", "*.py", "*.pyc"))
    shutil.copytree(code/"source", dest/"source", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    scripts = ["check_sources.py", "errata/verify_errata.py", "analyze.py",
               "sensitivity.py", "check_statistics.py", "cluster_tests.py",
               "review_levels.py", "seq_quality.py", "figures.py"]
    for script in scripts + ["review_stats.py", "model_stats.py"]:
        shutil.copy2(code/script, dest/script)
    for script in scripts:
        subprocess.run([sys.executable, "-B", script], cwd=dest, check=True)
    for folder in ("results", "figures"):
        shipped = {p.name for p in (root/folder).iterdir() if p.is_file()}
        rebuilt = {p.name for p in (dest/folder).iterdir() if p.is_file()}
        if shipped != rebuilt:
            raise ValueError(f"{folder}: missing or unexpected files {shipped ^ rebuilt}")
    tables = list((root/'results').glob("*.csv"))
    for f in tables:
        compare_csv(f, dest/'results'/f.name)
    figures = list((dest/'figures').iterdir())
    for f in figures:
        sig = {'.pdf': b'%PDF-', '.png': b'\x89PNG\r\n\x1a\n'}[f.suffix]
        if not f.read_bytes().startswith(sig):
            raise ValueError(f"Invalid figure format: {f.name}")
    print(f"PASS. Matched {len(tables)} CSVs. Rebuilt {len(figures)} graphics. Output: {dest}")


if __name__ == "__main__":
    run()
