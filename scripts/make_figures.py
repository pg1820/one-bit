"""Regenerate the seven figures (SVG, vector PDF and PNG preview) from their Python sources.

The three counts in the process figure (corrections logged while drafting, after the checks, and after
the independent audit) are set here; they are the rows of the last table of the report. Every script prints how many labels it placed and how many overlap;
the build stops if any figure reports an overlap or a label outside the canvas.
"""
import re
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
figs = root / "figs"
n_draft, n_late, n_audit = "8", "3", "12"  # corrected first positions: while drafting, after the checks, after the audit (two passes: 7 + 5)

bad = False
for script in sorted(figs.glob("fig[0-9]_*.py")):
    args = [n_draft, n_late, n_audit] if script.name.startswith("fig7") else []
    out = subprocess.run([sys.executable, script.name, *args], cwd=figs, capture_output=True, text=True)
    print(out.stdout.strip() or out.stderr.strip())
    if out.returncode or " 0 overlapping pairs, 0 outside" not in out.stdout:
        bad = True
sys.exit(1 if bad else 0)
