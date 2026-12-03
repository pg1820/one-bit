"""List how hard each column of the justified build is stretched (TeX badness: 100 = designed stretch used in full).

Run from the report directory, after a normal build: python3 ../scripts/column_stretch.py
"""
import re, subprocess, shutil, os
from pathlib import Path
shutil.copy('main.aux', '_diag.aux')
r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', '-jobname=_diag',
                    r'\AtBeginDocument{\vbadness=0 }\input{main}'], capture_output=True, text=True)
log = Path('_diag.log').read_text(errors='replace')
page, cols = 1, {}
for m in re.finditer(r'(Underfull|Loose|Tight) \\vbox \(badness (\d+)\)[^\n]*\\output is active|Overfull \\vbox \(([\d.]+)pt too high\)[^\n]*\\output is active|\[(\d+)(?=[\]\s{<])', log):
    if m.group(2):
        cols.setdefault(page, []).append(('+' if m.group(1) != 'Tight' else '-') + m.group(2))
    elif m.group(3):
        cols.setdefault(page, []).append('OVER ' + m.group(3))
    elif m.group(4) and int(m.group(4)) == page:
        page += 1
for k in sorted(cols):
    print(f'page {k:2d}:', '  '.join(cols[k]))
for f in Path('.').glob('_diag.*'): f.unlink()
