#!/bin/bash
# Build the report (three XeLaTeX passes) and render page previews.
set -e
cd "$(dirname "$0")/../report"
for i in 1 2 3; do
  xelatex -interaction=nonstopmode -halt-on-error main.tex > build.log 2>&1 || { echo "BUILD FAILED"; tail -25 build.log; exit 1; }
done
echo "pages: $(pdfinfo main.pdf | awk '/^Pages/{print $2}')"
grep -n "Overfull\|undefined\|multiply defined\|Float too large\|LaTeX Warning" main.log | grep -v "Font shape" | head -20 || true
rm -rf pages && mkdir pages
pdftoppm -r "${1:-70}" -png main.pdf pages/p
python3 - <<'PY'
from PIL import Image
import glob
fs=sorted(glob.glob('pages/p-*.png'))
ims=[Image.open(f) for f in fs]
w,h=ims[0].size
cols=5; rows=(len(ims)+cols-1)//cols
M=Image.new('RGB',(cols*w,rows*h),'white')
for i,im in enumerate(ims):
    M.paste(im,((i%cols)*w,(i//cols)*h))
M.save('pages/overview.png')
PY
