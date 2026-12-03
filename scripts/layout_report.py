"""Report, page by page, which figures, tables and headings land where, and how full each column is."""
import re, subprocess, sys
from pathlib import Path
pdf = sys.argv[1] if len(sys.argv) > 1 else 'main.pdf'
n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
print('pages:', n)
for p in range(1, n + 1):
    t = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), '-layout', pdf, '-'], capture_output=True, text=True).stdout
    caps = re.findall(r'^\s*((?:Figure|Table) \d+)\.', t, flags=re.M)
    heads = re.findall(r'(?:^|\s{3,})(\d(?:\.\d)?)\s{1,3}([A-Z][A-Za-z ,:\-’]{6,60})', t, flags=re.M)
    hs = []
    for num, title in heads:
        if re.match(r'^\d(\.\d)?$', num) and not title.strip().lower().startswith(('pixel', 'pro', 'ghz', 'xeon')):
            hs.append(num)
    print(f'p{p:>2}: floats {", ".join(caps) or "-":28s} | headings {" ".join(dict.fromkeys(hs))}')
# fill of the two columns on each page, from a render
import glob as _g, os as _o
for _f in _g.glob('/tmp/_lr-*.png'): _o.remove(_f)
subprocess.run(['pdftoppm', '-r', '40', '-png', pdf, '/tmp/_lr'], check=True)
from PIL import Image
import numpy as np, glob
for f in sorted(glob.glob('/tmp/_lr-*.png')):
    im = np.array(Image.open(f).convert('L')); h, w = im.shape
    body = im[int(h*0.06):int(h*0.925), :]
    def last_ink(a):
        rows = np.where((a < 190).sum(axis=1) > 0)[0]
        return 0 if len(rows) == 0 else (rows[-1] + 1) / a.shape[0]
    l = last_ink(body[:, int(w*0.11):int(w*0.49)]); r = last_ink(body[:, int(w*0.51):int(w*0.89)])
    print(f.split('-')[-1].replace('.png', ''), 'column fill: left %3.0f%%  right %3.0f%%' % (100*l, 100*r))

# stretched columns: "Underfull \vbox" warnings, attributed to the page that is shipped next
log = Path(pdf).with_suffix('.log').read_text(errors='replace')
page, out = 1, {}
for m in re.finditer(r'Underfull \\vbox \(badness (\d+)\) has occurred while \\output is active|\[(\d+)(?=[\]\s{<])', log):
    if m.group(1):
        out.setdefault(page, []).append(int(m.group(1)))
    elif m.group(2) and int(m.group(2)) == page:
        page += 1
print('stretched columns (badness by page):', {k: v for k, v in sorted(out.items())} or 'none')
print('overfull boxes:', len(re.findall(r'Overfull', log)), '| loose lines (badness 10000):', len(re.findall(r'Underfull \\hbox \(badness 10000\)', log)))
