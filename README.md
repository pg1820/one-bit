# ONE BIT: working files

CS-GY 6903 Applied Cryptography, End-to-End Security Design, Scenario 6 (Self-Sovereign Identity).
These are the project files of the report `projE2E_Pavlos_Giannakis.pdf`, which is submitted separately.
Everything here is what the report was built from.

| Folder | Contents |
|---|---|
| `report/` | LaTeX source: `main.tex`, `preamble.tex` (page design), `title.tex`, `sec1.tex` to `sec7.tex`, `floats.tex` (the figures and tables that span both columns), `refs.tex` |
| `figs/` | The seven figures. Each `figN_*.py` draws one figure with `figkit.py` and writes `.svg`, a vector `.pdf` (used in the report) and a `.png` preview. They contain no transparency, so a printer never has to rasterise them |
| `notes/` | `research_notes.md`: every figure quoted in the report with the source it was checked against. `design_decisions.md`: each design decision with the alternatives rejected. `date_check_output.txt`: output of the date-rule check |
| `scripts/` | `check_date_predicate.py` (exhaustive check of the date rule, quoted in Section 6.2), `make_figures.py`, `sort_refs.py`, `build.sh`, and `layout_report.py` and `column_stretch.py` (where each figure and table lands, and how far each column is stretched) |
| `proverif/` | The machine check: `gen.py` writes and runs 18 ProVerif models; `models/`, `logs/`, `results.txt`, and a README with the results |
| `bench/` | Timing of the published Longfellow prover in the workspace: logs, the build script as run, the small patch to the benchmark, and a README |
| `fonts/` | Source Serif 4, Source Sans 3 and Source Code Pro (Adobe, SIL Open Font License 1.1; licence texts included) |

## Rebuilding

Needs XeLaTeX (TeX Live), Python 3 with `fonttools`, `numpy` and `Pillow`, `rsvg-convert` (librsvg) and
poppler-utils. The three font families must also be installed for the system, because the SVG renderer
looks them up by name.

    python3 scripts/make_figures.py      # redraws the figures; fails if any two labels overlap
    scripts/build.sh                     # three XeLaTeX passes, writes report/main.pdf
    python3 scripts/sort_refs.py         # not needed: it would renumber the references by first citation in the source

The three correction counts shown in Figure 7 (while drafting, after the checks, after the independent
audit) are set at the top of `make_figures.py`; they are the rows of the last table of the report.

The report is set in two columns. Each figure or table that spans both columns is a macro in
`report/floats.tex`, called in a section file one page before the page whose top it takes. `\pagefit`,
`\colpad` and the spacers marked `%FP..%` are fixed adjustments of a few points that make the two columns
of a page end level; `python3 ../scripts/column_stretch.py`, run in `report/` after a build, lists any column
that is stretched.

The machine check needs ProVerif 2.05 (`python3 proverif/gen.py /path/to/proverif`, about 75 seconds).
