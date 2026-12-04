# LaTeX build of the EMSE manuscript (Springer svjour3)

Everything in this folder except `README.md` is **generated** from
`../manuscript/R1_emse.md` by `md2svjour.py`. Do not edit `main.tex`, `references_emse.bib` or
`fig_overview.tex` by hand. Change the Markdown (or `NEW_REFERENCES.md` / `../../references.bib`) and
regenerate.

| File | Content |
|---|---|
| `md2svjour.py` | converter (Python 3, stdlib only) |
| `main.tex` | `\documentclass[smallextended]{svjour3}`, `\journalname{Empirical Software Engineering}`, structured abstract, `\keywords`, tables (booktabs), figures, bibliography (`spbasic`, or `plainnat` if `spbasic.bst` is missing) |
| `references_emse.bib` | the cited entries of `10_paper/references.bib` (copied verbatim) plus entries built from `../manuscript/NEW_REFERENCES.md` (authors with initials from the manuscript reference list, title, venue, volume/number/pages, year, DOI or arXiv id) |
| `fig_overview.tex` | Figure 1 as a TikZ picture, generated from the fenced figure-spec block in the manuscript; `main.tex` loads it with `\input` |
| `main_check.tex`, `build/` | written only by `--check` (see below); not needed on Overleaf |

## Re-running the converter after manuscript changes

```sh
cd 10_paper/journal/latex
python3 -I -B md2svjour.py            # regenerates main.tex, references_emse.bib, fig_overview.tex
python3 -I -B md2svjour.py --check    # ... and runs the compile check
```

Options: `--src`, `--newrefs`, `--bib` and `--out` override the default paths. `--cite cite` writes
`\cite{…}` instead of the default `\citep{…}`.

The converter ends by printing **converter notes**. Read them after every run. They report things it
could not map cleanly: stray code fences, figure specs with no drawing, tables that may be too wide,
bibliography entries with incomplete author initials, keys that are cited but have no bibliography
source, and keys that are listed in the reference section but never cited.

### What the converter maps

| Markdown | LaTeX |
|---|---|
| `# Title`, the `[[AUTHORS]]` line under it | `\title`, `\author{\pending{AUTHORS}}`, `\institute{\pending{…}}` |
| `## Abstract` with `**Context.** …` paragraphs | `abstract` environment, one bold run-in label per part |
| `**Keywords:** a · b · c` | `\keywords{a \and b \and c}` |
| `## 5 Title`, `### 5.3 Title`, `####` | `\section`/`\subsection`/`\subsubsection` with `\label{sec:5.3}` (numbers are stripped, and LaTeX renumbers in the same order) |
| `## Appendix A: Title` | `\appendix` + `\section{Title}\label{app:A}` |
| `## References` | skipped: the bibliography comes from `references_emse.bib` |
| `**Table 3.** caption` + pipe table + `ᵃ …` note lines | `table` with `tabular`, or `table*` with `tabularx` when wide; booktabs rules; the manuscript's own number is kept (Table 8, A1, D1 …) |
| `**Figure N (specification).** …` + a fenced block | TikZ figure (`fig_overview.tex`) |
| `**Figure N (specification).** …` with no fenced block | framed red placeholder; the spec text becomes the caption |
| `[Key]`, `[K1, K2]` | `~\citep{Key}`; `(… [Key])` becomes `\citealp`; `Barr et al. [Barr2015]` becomes `\citeyearpar` |
| `[[PENDING-…]]` and other `[[…]]` | `\pending{…}`: red, bracketed, impossible to miss |
| `[^id]` + `[^id]: text` | `\footnote{text}` |
| `**b**`, `*i*`, `` `code` ``, `\*`, `> quote`, nested `-`/`1.` lists | `\textbf`, `\emph`, `\texttt` (breakable), `*`, `quote`, `itemize`/`enumerate` |
| κ α ≥ ≤ → × − · – — … `10⁻⁶` `ᵃ` | maths or text equivalents |

Cross-references such as "Section 6.2" and "Table 3" stay literal text (with a non-breaking space). They
are not `\ref`s, so they stay correct only while the Markdown numbering matches LaTeX's order. It does
now, because the converter fixes table and figure numbers to the manuscript's.

## Building on Overleaf with the real Springer template

`svjour3.cls` is not in this repository and must come from Springer's template.

1. On Overleaf choose **New Project → Templates** and search for *Springer*. Open the **"Springer
   Journal Template (svjour3)"** / "LaTeX2e template for Springer journals" entry, the one whose files
   include `svjour3.cls`, `svglov3.clo` and `spbasic.bst`, and click **Open as Template**. (Springer's
   newer `sn-jnl` "Springer Nature" template is a different class. `main.tex` is written for svjour3.)
2. Delete or rename the template's own example `.tex` file, but **keep** `svjour3.cls`, `svglov3.clo`
   and `spbasic.bst` (and the other `.bst` files).
3. Upload from this folder: `main.tex`, `references_emse.bib` and `fig_overview.tex`. Upload any figure
   PDFs too, if the converter notes say a figure is included. At present no PDF figure is referenced,
   because the manuscript does not cite `fig_kind_direction.pdf`.
4. In **Menu → Settings** set *Main document* to `main.tex` and *Compiler* to **pdfLaTeX**.
5. Recompile. Overleaf runs pdflatex → bibtex → pdflatex ×2 automatically.
6. Check the log for overfull boxes in the wide tables (`table*`). Text in red brackets is a `\pending`
   placeholder for results that are not in yet.

After a manuscript change: re-run `md2svjour.py` locally and re-upload `main.tex`,
`references_emse.bib` and `fig_overview.tex`, overwriting the old copies.

For submission, Springer's editorial system builds from the same files. Upload `main.tex`, the `.bib`
(or the generated `main.bbl` from Overleaf: **Logs and output files → Other logs and files**),
`fig_overview.tex` and the class files if the system asks for them.

## The compile check (`--check`)

`--check` writes `main_check.tex`: the same body under `\documentclass{article}`, with the text width set
to svjour3 smallextended's 119 mm and stubs for the svjour3-only commands (`\journalname`, `\institute`,
`\keywords`, `\smartqed`, `\email`). It then:

1. runs **static checks** on the generated LaTeX: brace balance, `\begin`/`\end` nesting, cell count of
   every table row against its column spec, every `\cite` key present in `references_emse.bib`, and
   leftover non-ASCII symbols;
2. if a LaTeX installation is present, compiles in `build/` with `pdflatex`, `bibtex` and `pdflatex` ×2,
   and reports pages, errors, undefined citations, overfull and underfull boxes, and other LaTeX warnings;
3. if `pdflatex` cannot start, it runs `bibtex` alone (`plain.bst`) on a synthetic `.aux` that contains
   every cited key. That checks that the `.bib` parses and that every citation resolves.

**Local status (2026-12-05).** This machine has only TeX Live's basic set: the `pdftex` and `bibtex`
binaries and plain TeX. It has no LaTeX kernel (`latex.ltx` / `pdflatex.fmt`) and none of
booktabs, tabularx, tikz or natbib. Step 2 therefore cannot run here, and steps 1 and 3 pass. For a
full local check, install TeX Live's LaTeX collections (on Arch/Manjaro: `texlive-latex`,
`texlive-latexrecommended`, `texlive-latexextra`, `texlive-pictures`, `texlive-fontsrecommended`,
`texlive-bibtexextra`), or compile `main_check.tex` with `references_emse.bib` and `fig_overview.tex`
on Overleaf with no template.
