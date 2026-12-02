"""Reorder the \\bibitem entries of report/refs.tex by order of first citation (read from main.aux)."""
import re
from pathlib import Path

rep = Path(__file__).resolve().parent.parent / "report"
aux = (rep / "main.aux").read_text(encoding="utf-8", errors="replace")
order = []
for m in re.finditer(r"\\citation\{([^}]*)\}", aux):
    for k in m.group(1).split(","):
        k = k.strip()
        if k and k not in order:
            order.append(k)
src = (rep / "refs.tex").read_text(encoding="utf-8")
head, rest = src.split("\\raggedright\\hyphenpenalty=10000\\interlinepenalty=10000\n", 1)
body, tail = rest.split("\\end{thebibliography}", 1)
items = re.findall(r"(\\bibitem\{([^}]*)\}.*?)(?=\\bibitem\{|\Z)", body, flags=re.S)
by_key = {k: t.strip() for t, k in items}
missing = [k for k in order if k not in by_key]
unused = [k for k in by_key if k not in order]
assert not missing, f"cited but not in the list: {missing}"
new = [by_key[k] for k in order] + [by_key[k] for k in unused]
(rep / "refs.tex").write_text(head + "\\raggedright\\hyphenpenalty=10000\\interlinepenalty=10000\n" + "\n".join(new) + "\n\\end{thebibliography}" + tail,
                              encoding="utf-8")
print(f"{len(order)} cited, {len(unused)} uncited (kept at the end): {unused}")
