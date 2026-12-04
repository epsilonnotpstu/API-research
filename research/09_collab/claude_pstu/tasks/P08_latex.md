# Task P08: LaTeX (Springer svjour3) build of the EMSE manuscript

Working directory `research/`. Source: `10_paper/journal/manuscript/R1_emse.md` (Markdown; the content owner may still revise it — so build a **repeatable converter**, not a one-off hand conversion). Existing helpers for reference: `10_paper/latex/md2acm.py` (earlier Markdown→ACM converter), `10_paper/make_bib.py`, `10_paper/references.bib`, `10_paper/journal/manuscript/NEW_REFERENCES.md`.

## Do
1. Write `10_paper/journal/latex/md2svjour.py` (stdlib only) that converts `R1_emse.md` into `10_paper/journal/latex/main.tex` for Springer's **svjour3** class (`\documentclass[smallextended]{svjour3}`, `\journalname{Empirical Software Engineering}`, structured abstract, `\keywords`, `\section`…, tables as `tabular`/`table*` with booktabs where possible, figure placeholders from the fenced figure-spec blocks, `[[…]]` placeholders rendered visibly in red via a `\pending{}` macro, citations `[Key]` → `\cite{Key}`), plus `references_emse.bib` = existing `references.bib` entries used + new entries built from `NEW_REFERENCES.md` (author, title, venue, year, DOI). Use `spbasic` bibliography style (fallback `plainnat` if absent).
2. **svjour3.cls is not installed locally** and must not be downloaded by you. Provide a compile check that substitutes `article` (a `--check` flag that writes `main_check.tex` with `\documentclass{article}` and stub macros for svjour3-only commands) and compile it with `pdflatex` + `bibtex` (both installed) to catch LaTeX errors, undefined citations and overfull tables. Iterate until it compiles without errors; report remaining warnings.
3. Write `10_paper/journal/latex/README.md`: how to build on Overleaf with the real Springer template (upload `main.tex`, `references_emse.bib`, figures; select the Springer journal template that provides svjour3), and how to re-run the converter after manuscript changes.
4. Generate the overview figure (the fenced figure-spec in the manuscript) as a TikZ picture in `fig_overview.tex` included by `main.tex`; also include `10_paper/figures/fig_kind_direction.pdf` if the manuscript references it.

## Rules
- Only create files under `10_paper/journal/latex/`. Do not modify the manuscript or other files. No git. No network downloads.
- Reply with: compile status of the check build (pages, errors, warnings), undefined citations, and anything the converter cannot handle.
