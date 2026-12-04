#!/usr/bin/env python3
"""Convert the EMSE manuscript (Markdown) into a Springer svjour3 LaTeX source.

Outputs (next to this script, unless --out is given):
  main.tex              \\documentclass[smallextended]{svjour3}, Empirical Software Engineering
  references_emse.bib   entries of ../../references.bib that are cited + entries built from NEW_REFERENCES.md
  fig_overview.tex      TikZ version of the fenced figure-spec block (Figure 1)
With --check also:
  main_check.tex        the same body under \\documentclass{article} with stubs for svjour3-only commands,
                        compiled in build/ with pdflatex + bibtex when a LaTeX installation is present;
                        otherwise static checks (braces, environments, table columns, citations, unicode)
                        and a real bibtex run on a synthetic .aux.

Stdlib only. Re-run after every manuscript change:
  python3 -I -B md2svjour.py            # regenerate main.tex, references_emse.bib, fig_overview.tex
  python3 -I -B md2svjour.py --check    # ... and run the compile check

Handled Markdown subset: '# title', '## n Section', '### n.m Sub', '#### ...', '## Appendix X: Title',
'## Abstract' (bold run-in parts -> structured abstract, '**Keywords:** a · b'), '## References' (skipped;
the .bib is generated instead), pipe tables preceded by '**Table X.** caption' and followed by superscript
notes (ᵃ, ᵇ ...), '**Figure N (specification).** ...' optionally followed by a ```fenced``` spec, nested
'-'/'1.' lists, '> ' quotes, '[^id]' footnotes, **bold**, *italic*, `code`, '\\*', [Key, Key] citations,
[[...]] placeholders -> \\pending{...}, unicode maths (κ α ≥ ≤ → × − ⁻⁶ ...).
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent.parent                      # 10_paper/
DEF_SRC = HERE.parent / 'manuscript' / 'R1_emse.md'
DEF_NEWREF = HERE.parent / 'manuscript' / 'NEW_REFERENCES.md'
DEF_BIB = PAPER / 'references.bib'
KIND_FIG = PAPER / 'figures' / 'fig_kind_direction.pdf'

WARN = []


def warn(msg):
    WARN.append(msg)


# ----------------------------------------------------------------------------------------------- inline
SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')
SUPLET = {'ᵃ': 'a', 'ᵇ': 'b', 'ᶜ': 'c', 'ᵈ': 'd', 'ᵉ': 'e', 'ᶠ': 'f'}
UNI = [('≥', r'$\geq$'), ('≤', r'$\leq$'), ('→', r'$\rightarrow$'), ('←', r'$\leftarrow$'), ('↔', r'$\leftrightarrow$'),
       ('κ', r'$\kappa$'), ('α', r'$\alpha$'), ('β', r'$\beta$'), ('χ', r'$\chi$'), ('±', r'$\pm$'), ('≈', r'$\approx$'),
       ('×', r'$\times$'), ('−', r'$-$'), ('·', r'$\cdot$'), ('–', '--'), ('—', '---'), ('“', '``'), ('”', "''"),
       ('’', "'"), ('‘', '`'), ('…', r'\ldots{}'), ('§', r'\S{}'), ('\u00a0', '~'), ('\u2009', r'\,'), ('✓', r'$\checkmark$'),
       ('⚠️', r'\textsuperscript{\dag}'), ('⚠', r'\textsuperscript{\dag}')]
KEY = r'[A-Za-z]+\d{3,4}(?:_\d{4,5})?'
CITE_RE = re.compile(r'\[(' + KEY + r'(?:\s*,\s*' + KEY + r')*)\]')
CITED = []          # keys in order of first citation
CITE_CMD = 'citep'
CITE_IN_PAREN = 'citealp'


def esc(t):
    return (t.replace('\\', '\x01').replace('&', r'\&').replace('%', r'\%').replace('$', r'\$').replace('#', r'\#')
            .replace('_', r'\_').replace('{', r'\{').replace('}', r'\}').replace('~', r'\textasciitilde{}')
            .replace('^', r'\textasciicircum{}').replace('<', r'\textless{}').replace('>', r'\textgreater{}')
            .replace('\x01', r'\textbackslash{}'))


def code(t):
    s = esc(t)
    for a in ('/', r'\_', '.', ':', '-'):
        s = s.replace(a, a + r'\allowbreak{}')
    return r'\texttt{' + s + '}'


def find_placeholders(t):
    """Return list of (start, end, inner) for [[...]] with balanced single brackets inside."""
    out, i = [], 0
    while True:
        s = t.find('[[', i)
        if s < 0:
            return out
        depth, j = 0, s
        while j < len(t):
            if t[j] == '[':
                depth += 1
            elif t[j] == ']':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if depth != 0:
            warn(f'unbalanced [[ placeholder: {t[s:s + 60]!r}')
            return out
        out.append((s, j + 1, t[s + 2:j - 1]))
        i = j + 1


def cites(keys):
    ks = [k.strip() for k in keys.split(',')]
    for k in ks:
        if k not in CITED:
            CITED.append(k)
    return ','.join(ks)


def inline(t):
    """Markdown inline -> LaTeX. Protect code, placeholders and citations first, then escape, then restore."""
    keep = []

    def stash(v):
        keep.append(v)
        return f'\x00{len(keep) - 1}\x00'

    # placeholders (may contain brackets)
    for s, e, inner in reversed(find_placeholders(t)):
        t = t[:s] + stash(r'\pending{' + inline(inner) + '}') + t[e:]
    t = re.sub(r'`([^`]+)`', lambda m: stash(code(m.group(1))), t)
    t = t.replace(r'\*', stash('*'))
    # citation directly inside parentheses: "(... [Key])" -> "(... \citealp{Key})"
    t = re.sub(r'(\([^()\[\]]*?)\s*' + CITE_RE.pattern + r'\)',
               lambda m: m.group(1) + ' ' + stash('\\' + CITE_IN_PAREN + '{' + cites(m.group(2)) + '}') + ')', t)
    # "Barr et al. [Barr2015]": the authors are already in the text -> year only (author-year styles)
    if CITE_CMD == 'citep':
        t = re.sub(r'(et al\.|\b[A-Z][a-z]+ and [A-Z][a-z]+)\s*\[(' + KEY + r')\]',
                   lambda m: m.group(1) + stash(r'~\citeyearpar{' + cites(m.group(2)) + '}'), t)
    t = re.sub(r'\s*' + CITE_RE.pattern, lambda m: stash('~\\' + CITE_CMD + '{' + cites(m.group(1)) + '}'), t)
    t = re.sub(r'(\d+(?:\.\d+)?)\s*×\s*10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)',
               lambda m: stash(f'${m.group(1)} \\times 10^{{{m.group(2).translate(SUP)}}}$'), t)
    t = re.sub(r'10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)', lambda m: stash(f'$10^{{{m.group(1).translate(SUP)}}}$'), t)
    t = re.sub('[' + ''.join(SUPLET) + ']+', lambda m: stash(r'\textsuperscript{' + ''.join(SUPLET[c] for c in m.group(0)) + '}'), t)
    t = re.sub(r'(?<![\w-])->(?![\w-])|(?<=\s)->(?=\s)', '→', t)
    t = re.sub(r'\b(S\d)-(S\d)\b', '\\1–\\2', t)
    t = re.sub(r'"([^"\n]+)"', '“\\1”', t)
    t = esc(t)
    for a, b in UNI:
        t = t.replace(a, b)
    t = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'\\emph{\1}', t)
    t = re.sub(r'\b(Table|Tables|Section|Sections|Figure|Figures|Appendix|Appendices) (?=[A-Z]?\d)', r'\1~', t)
    for _ in range(3):
        t = re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m.group(1))], t)
    return t


# ----------------------------------------------------------------------------------------------- blocks
def split_row(r):
    r = r.strip()
    if r.startswith('|'):
        r = r[1:]
    if r.endswith('|'):
        r = r[:-1]
    return [c.strip() for c in r.split('|')]


def table(rows, caption, notes, label):
    cells = [split_row(r) for r in rows if not re.match(r'^\s*\|?\s*:?-{2,}', r)]
    n = max(len(c) for c in cells)
    for c in cells:
        if len(c) != n:
            warn(f'Table {label}: row with {len(c)} cells padded to {n}: {c[:2]}')
            c += [''] * (n - len(c))
    # Width estimate in mm (no TeX metrics available): average glyph width per font size, +10% for bold,
    # tabcolsep on both sides of each column; \linewidth of svjour3 smallextended = 119 mm.
    def plain(s):
        s = re.sub(r'\[\[.*?\]\]', 'xxxxx ' * 6, s)
        s = re.sub(r'\d+(?:\.\d+)?\s*×\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+', '0.0x10-0', s)
        return s
    def est(s):
        bold = 1.1 if s.startswith('**') else 1.0
        return len(re.sub(r'[*`]', '', plain(s))) * bold
    width = [max(est(c[j]) for c in cells) for j in range(n)]
    # TeX can break at spaces and after explicit hyphens/slashes (and after _ . : in `code`, see code())
    longest_word = [max(max((len(w) for w in re.split(r'[\s/-]+|(?<=[_.:])', re.sub(r'[*`]', '', plain(c[j])))), default=0)
                        for c in cells) for j in range(n)]
    AVAIL = 119.0
    choice = None
    for size, cw, sep in ((r'\small', 1.59, 4.2), (r'\footnotesize', 1.41, 4.2), (r'\scriptsize', 1.23, 2.8)):
        if sum(width) * cw + n * sep <= AVAIL:
            choice = (size, cw, sep, ['l'] * n)
            break
    if choice is None:
        size, cw, sep = r'\scriptsize', 1.23, 2.8
        cols = ['l'] * n
        for j in sorted(range(n), key=lambda j: -width[j]):
            cols[j] = 'X'
            fixed = sum(width[k] * cw for k in range(n) if cols[k] == 'l')
            nx = cols.count('X')
            min_x = max(longest_word[k] * cw for k in range(n) if cols[k] == 'X')
            if fixed + n * sep + nx * max(min_x, 12) <= AVAIL:
                break
        else:
            warn(f'Table {label}: probably too wide even with all columns wrapping; check for overfull boxes')
        choice = (size, cw, sep, cols)
    size, cw, sep, cols = choice
    if 'X' in cols:
        spec, env, tab = ''.join(cols).replace('X', r'>{\raggedright\arraybackslash}X'), 'table*', 'tabularx'
    else:
        spec, env, tab = ''.join(cols), 'table', 'tabular'
    out = [f'\\begin{{{env}}}[tbp]', r'\centering', size]
    if sep < 4:
        out.append(r'\setlength{\tabcolsep}{4pt}')
    m = re.match(r'^([A-Z]?)(\d+)$', label or '')
    if m:
        out.append(r'\renewcommand{\thetable}{' + m.group(1) + r'\arabic{table}}\setcounter{table}{' + str(int(m.group(2)) - 1) + '}')
    if caption is not None:
        out.append(r'\caption{' + caption + '}' + (r'\label{tab:' + label + '}' if label else ''))
    out.append(f'\\begin{{{tab}}}' + (r'{\linewidth}' if tab == 'tabularx' else '') + '{@{}' + spec + '@{}}')
    out.append(r'\toprule')
    for i, c in enumerate(cells):
        out.append(' & '.join(inline(x) for x in c) + r' \\')
        if i == 0:
            out.append(r'\midrule')
        elif i == len(cells) - 2 and re.match(r'^\*\*', c and cells[-1][0] or ''):
            out.append(r'\midrule')
    out += [r'\bottomrule', f'\\end{{{tab}}}']
    if notes:
        out.append(r'\par\smallskip\begin{minipage}{\linewidth}\footnotesize')
        out += [inline(x) + r'\par' for x in notes]
        out.append(r'\end{minipage}')
    out.append(f'\\end{{{env}}}')
    if m:
        out.append(r'\renewcommand{\thetable}{\arabic{table}}')
    return out


def lists(block):
    """block: list of (indent, ordered, text) -> nested itemize/enumerate"""
    out, stack = [], []
    base = min(b[0] for b in block)
    for ind, ordered, text in block:
        lvl = (ind - base) // 2
        env = 'enumerate' if ordered else 'itemize'
        while len(stack) > lvl + 1:
            out.append(r'\end{' + stack.pop() + '}')
        if len(stack) == lvl + 1 and stack[-1] != env:
            out.append(r'\end{' + stack.pop() + '}')
        while len(stack) < lvl + 1:
            stack.append(env)
            out.append(r'\begin{' + env + '}')
        out.append(r'\item ' + inline(text))
    while stack:
        out.append(r'\end{' + stack.pop() + '}')
    return out


FIG_SPEC_RE = re.compile(r'^\*\*Figure (\d+) \(specification\)\.\*\*\s*(.*)$')
TAB_CAP_RE = re.compile(r'^\*\*Table ([A-Z]?\d+)\.\*\*\s*(.*)$')
LIST_RE = re.compile(r'^(\s*)([-*]|\d+\.)\s+(.*)$')


def tikz_overview(spec_lines):
    """Fenced spec -> TikZ. Lines at column 0 start a box ('PHASE I   Exploration    body'); indented lines starting
    with '|' label the arrow into the next box; other indented lines continue the current box."""
    boxes, arrows, cur_arrow = [], [], None
    for raw in spec_lines:
        if not raw.strip():
            continue
        if raw[0] != ' ':
            parts = re.split(r'\s{2,}', raw.strip(), maxsplit=2)
            pm = re.match(r'^(PHASE\s+[IVX]+)\s+(\S.*)$', parts[0])
            if len(parts) == 2 and pm:            # 'PHASE III Robustness  body' (single space after the numeral)
                parts = [pm.group(1), pm.group(2), parts[1]]
            head = parts[0] + (': ' + parts[1] if len(parts) > 2 else '')
            body = parts[-1] if len(parts) > 1 else ''
            boxes.append([head, [body]])
            arrows.append(cur_arrow)
            cur_arrow = None
        elif raw.strip().startswith('|'):
            cur_arrow = raw.strip()[1:].strip()
        elif boxes:
            boxes[-1][1].append(raw.strip())
        else:
            warn(f'figure spec line before first box ignored: {raw!r}')
    phase_word = lambda h: re.sub(r'^PHASE\b', 'Phase', h)
    out = ['% Generated by md2svjour.py from the fenced figure spec in R1_emse.md -- edit the Markdown, then regenerate.',
           r'\begin{tikzpicture}[',
           r'  box/.style={draw=black!65, fill=black!4, rounded corners=2pt, align=left, text width=0.94\linewidth,',
           r'              inner xsep=6pt, inner ysep=5pt, font=\footnotesize},',
           r'  arr/.style={-{Stealth[length=5pt]}, thick, black!70}]']
    for i, (head, body) in enumerate(boxes):
        txt = r'\textbf{' + inline(phase_word(head)) + r'}\\[1pt] ' + r'\\ '.join(inline(b) for b in body if b)
        pos = '' if i == 0 else f', below=8mm of b{i - 1}'
        out.append(f'\\node[box{pos}] (b{i}) {{{txt}}};')
    for i in range(1, len(boxes)):
        lab = arrows[i]
        node = f' node[right, font=\\scriptsize\\itshape, align=left] {{{inline(lab)}}}' if lab else ''
        out.append(f'\\draw[arr] (b{i - 1}.south) --{node} (b{i}.north);')
    out.append(r'\end{tikzpicture}')
    if not boxes:
        warn('figure spec produced no boxes')
    return '\n'.join(out) + '\n'


def convert(md, outdir):
    lines = md.splitlines()
    # footnote definitions
    foot = {}
    keep_lines = []
    for l in lines:
        m = re.match(r'^\[\^([^\]]+)\]:\s*(.*)$', l)
        if m:
            foot[m.group(1)] = m.group(2)
        else:
            keep_lines.append(l)
    lines = keep_lines

    title, authors, note = '', None, None
    abstract, keywords, body = [], [], []
    ref_keys_listed = set()
    mode = None
    in_app = False
    figs = {}
    i = 0

    def para_text(txt):
        txt = re.sub(r'\[\^([^\]]+)\]', lambda m: '\x02' + m.group(1) + '\x03', txt)
        out = inline(txt)

        def fn(m):
            k = m.group(1)
            if k not in foot:
                warn(f'footnote [^{k}] has no definition')
                return ''
            return r'\footnote{' + inline(foot[k]) + '}'
        return re.sub('\x02([^\x03]+)\x03', fn, out)

    def next_nonblank(j):
        while j < len(lines) and not lines[j].strip():
            j += 1
        return j

    while i < len(lines):
        l = lines[i]
        s = l.strip()
        if l.startswith('# ') and not title:
            title = l[2:].strip()
            i += 1
            continue
        front = title and mode is None and not abstract and not any(b.strip() for b in body)
        if front and not authors and s.startswith('[[') and s.endswith(']]'):
            authors = s[2:-2]
            i += 1
            continue
        if front and s.startswith('*') and not s.startswith('**'):
            note = s
            i += 1
            continue
        if s == '---':
            i += 1
            continue
        m = re.match(r'^(#{2,4})\s+(.*)$', l)
        if m:
            lev, raw = len(m.group(1)), m.group(2).strip()
            if raw.lower() == 'abstract':
                mode = 'abstract'
            elif raw.lower() == 'references':
                mode = 'refs'
            else:
                mode = None
                am = re.match(r'^Appendix ([A-Z])\s*:\s*(.*)$', raw)
                if am and lev == 2:
                    if not in_app:
                        body.append(r'\appendix')
                        in_app = True
                    body.append(f'\\section{{{inline(am.group(2))}}}\\label{{app:{am.group(1)}}}')
                else:
                    nm = re.match(r'^(\d+(?:\.\d+)*)\.?\s+(.*)$', raw)
                    num, txt = (nm.group(1), nm.group(2)) if nm else (None, raw)
                    cmd = {2: 'section', 3: 'subsection', 4: 'subsubsection'}[lev]
                    star = '' if num or in_app else '*'
                    body.append('')
                    body.append(f'\\{cmd}{star}{{{inline(txt)}}}' + (f'\\label{{sec:{num}}}' if num else ''))
            i += 1
            continue
        if mode == 'refs':
            for k in CITE_RE.findall(l):
                ref_keys_listed.update(x.strip() for x in k.split(','))
            i += 1
            continue
        if mode == 'abstract':
            if not s:
                i += 1
                continue
            km = re.match(r'^\*\*Keywords:?\*\*:?\s*(.*)$', s)
            if km:
                keywords = [x.strip() for x in re.split(r'\s*[·;]\s*', km.group(1)) if x.strip()]
            else:
                pm = re.match(r'^\*\*(.+?)\*\*\s*(.*)$', s)
                abstract.append(r'\textbf{' + inline(pm.group(1)) + '} ' + para_text(pm.group(2)) if pm else para_text(s))
            i += 1
            continue
        # fenced code
        if s.startswith('```'):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith('```'):
                j += 1
            prev_closed = i > 0 and lines[i - 1].strip() == '```'
            if j >= len(lines) or prev_closed:
                warn(f'manuscript line {i + 1}: stray ``` fence (no matching close or directly after a closing fence) ignored')
                i += 1
                continue
            body += [r'\begin{verbatim}'] + lines[i + 1:j] + [r'\end{verbatim}']
            warn(f'manuscript line {i + 1}: fenced block not attached to a figure spec, rendered as verbatim')
            i = j + 1
            continue
        # figure spec
        fm = FIG_SPEC_RE.match(s)
        if fm:
            num, cap = fm.group(1), fm.group(2)
            cap_clean = re.sub(r';?\s*to be redrawn as a vector figure\.?', '.', cap).replace('..', '.')
            j = next_nonblank(i + 1)
            if j < len(lines) and lines[j].strip().startswith('```'):
                k = j + 1
                while k < len(lines) and not lines[k].strip().startswith('```'):
                    k += 1
                spec = lines[j + 1:k]
                fname = 'fig_overview' if not figs else f'fig_spec{num}'
                (outdir / f'{fname}.tex').write_text(tikz_overview(spec), encoding='utf-8')
                figs[num] = fname
                body += [r'\begin{figure}[tbp]', r'\centering', r'\renewcommand{\thefigure}{' + num + '}',
                         f'\\input{{{fname}}}', r'\caption{' + inline(cap_clean) + r'}\label{fig:' + num + '}',
                         r'\end{figure}', r'\setcounter{figure}{' + num + '}\\renewcommand{\\thefigure}{\\arabic{figure}}']
                i = k + 1
            else:
                body += [r'\begin{figure}[tbp]', r'\centering', r'\renewcommand{\thefigure}{' + num + '}',
                         r'\fbox{\parbox{0.92\linewidth}{\centering\vspace{1.2cm}\pending{Figure ' + num +
                         r' not yet drawn; see the specification in the caption.}\vspace{1.2cm}}}',
                         r'\caption{' + inline(cap) + r'}\label{fig:' + num + '}', r'\end{figure}',
                         r'\setcounter{figure}{' + num + '}\\renewcommand{\\thefigure}{\\arabic{figure}}']
                warn(f'Figure {num}: specification only (no fenced block) -> placeholder box with \\pending')
                i += 1
            continue
        # table with caption
        tm = TAB_CAP_RE.match(s)
        if tm:
            j = next_nonblank(i + 1)
            if j < len(lines) and lines[j].lstrip().startswith('|'):
                label, cap = tm.group(1), tm.group(2)
                rows = []
                while j < len(lines) and lines[j].lstrip().startswith('|'):
                    rows.append(lines[j])
                    j += 1
                notes = []
                k = next_nonblank(j)
                while k < len(lines) and lines[k].strip() and lines[k].strip()[0] in SUPLET:
                    notes.append(lines[k].strip())
                    k += 1
                if notes:
                    j = k
                body += [''] + table(rows, inline(cap), notes, label) + ['']
                i = j
                continue
        if l.lstrip().startswith('|'):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith('|'):
                rows.append(lines[i])
                i += 1
            warn('table without a "**Table X.**" caption rendered without caption')
            body += table(rows, None, [], None)
            continue
        if LIST_RE.match(l) and not re.match(r'^\s*\*\*', l):
            blk = []
            while i < len(lines) and (LIST_RE.match(lines[i]) or (lines[i].startswith('  ') and lines[i].strip() and blk)):
                mm = LIST_RE.match(lines[i])
                if mm:
                    blk.append((len(mm.group(1)), mm.group(2)[0].isdigit(), mm.group(3)))
                else:
                    blk[-1] = (blk[-1][0], blk[-1][1], blk[-1][2] + ' ' + lines[i].strip())
                i += 1
            body += lists(blk)
            continue
        if s.startswith('>'):
            q = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                q.append(lines[i].strip()[1:].strip())
                i += 1
            body += [r'\begin{quote}', para_text(' '.join(q)), r'\end{quote}']
            continue
        if not s:
            body.append('')
            i += 1
            continue
        # paragraph: join following text lines
        p = [s]
        i += 1
        while i < len(lines):
            n = lines[i]
            ns = n.strip()
            if (not ns or ns == '---' or n.startswith('#') or ns.startswith('|') or ns.startswith('```') or ns.startswith('>')
                    or LIST_RE.match(n) or FIG_SPEC_RE.match(ns) or TAB_CAP_RE.match(ns)):
                break
            p.append(ns)
            i += 1
        body.append(para_text(' '.join(p)))
    return dict(title=title, authors=authors, note=note, abstract=abstract, keywords=keywords, body=body,
                ref_keys_listed=ref_keys_listed, figs=figs)


# ----------------------------------------------------------------------------------------------- bibliography
def parse_bib(text):
    entries, i = {}, 0
    while True:
        m = re.compile(r'@(\w+)\s*\{\s*([^,\s]+)\s*,').search(text, i)
        if not m:
            return entries
        depth, j = 0, text.index('{', m.start())
        while j < len(text):
            if text[j] == '{':
                depth += 1
            elif text[j] == '}':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        entries[m.group(2)] = text[m.start():j + 1]
        i = j + 1


JOURNALS = {
    'ACM TOSEM': 'ACM Transactions on Software Engineering and Methodology',
    'IEEE TSE': 'IEEE Transactions on Software Engineering',
    'STVR': 'Software Testing, Verification and Reliability',
    'PNAS': 'Proceedings of the National Academy of Sciences',
    'Patterns': 'Patterns', 'ACM Computing Surveys': 'ACM Computing Surveys',
    'Empirical Software Engineering': 'Empirical Software Engineering',
    'Controlled Clinical Trials': 'Controlled Clinical Trials', 'Statistics in Medicine': 'Statistics in Medicine',
}
CONFS = {
    'ICSE-NIER': 'Proceedings of the IEEE/ACM International Conference on Software Engineering: New Ideas and Emerging Results (ICSE-NIER)',
    'ICSE-Companion': 'Proceedings of the IEEE/ACM International Conference on Software Engineering: Companion Proceedings (ICSE-Companion)',
    'ICSE': 'Proceedings of the IEEE/ACM International Conference on Software Engineering (ICSE)',
    'MSR': 'Proceedings of the IEEE/ACM International Conference on Mining Software Repositories (MSR)',
    'ASE': 'Proceedings of the IEEE/ACM International Conference on Automated Software Engineering (ASE)',
    'ICST': 'Proceedings of the IEEE International Conference on Software Testing, Verification and Validation (ICST)',
    'ICPC': 'Proceedings of the IEEE/ACM International Conference on Program Comprehension (ICPC)',
    'ECOOP': 'European Conference on Object-Oriented Programming (ECOOP)',
    'ECMFA': 'European Conference on Modelling Foundations and Applications (ECMFA)',
    'ICWE': 'International Conference on Web Engineering (ICWE)',
    'AAAI': 'Proceedings of the AAAI Conference on Artificial Intelligence',
    'ICLR': 'International Conference on Learning Representations (ICLR)',
    'ISSTA': 'Proceedings of the ACM SIGSOFT International Symposium on Software Testing and Analysis (ISSTA)',
    'Findings of EMNLP': 'Findings of the Association for Computational Linguistics: EMNLP',
    'NeurIPS': 'Advances in Neural Information Processing Systems (NeurIPS)',
}
PARTICLES = ('van', 'von', 'de', 'der', 'di', 'da', 'del', 'le', 'la')


def manuscript_ref_list(md):
    """'- [Key] Surname I, Surname I, et al. (2019) ...' -> {key: {surname: initials}}"""
    out = {}
    for m in re.finditer(r'^- \[(' + KEY + r')\]\s+(.+?)\s+\((\d{4})\)', md, re.M):
        names = []                                   # ordered (surname, initials): surnames can repeat
        for a in m.group(2).split(', '):
            a = a.strip()
            if a.startswith('et al'):
                continue
            nm = re.match(r'^(.*\S)\s+([A-Z]{1,3})$', a)
            if nm:
                names.append((nm.group(1), nm.group(2)))
        out[m.group(1)] = (names, m.group(3))
    return out


def initials_for(names, idx, surname):
    if idx < len(names) and names[idx][0] == surname:
        return names[idx][1]
    hits = [n[1] for n in names if n[0] == surname]
    return hits[0] if len(hits) == 1 else None


def bib_author(surname, initials):
    if initials:
        return f'{surname}, ' + ' '.join(c + '.' for c in initials)
    if ' ' in surname and not surname.split()[0].lower() in PARTICLES:
        return '{' + surname + '}'
    return surname


def new_entries(newref_md, md):
    inits = manuscript_ref_list(md)
    out = {}
    for l in newref_md.splitlines():
        if not l.startswith('| ') or l.startswith('| Key') or l.startswith('|---'):
            continue
        cells = split_row(l)
        if len(cells) < 3 or not re.match('^' + KEY + '$', cells[0]):
            continue
        key, ref, doi = cells[0], cells[1], cells[2]
        a_end = ref.index('. ')
        authors = [a.strip() for a in ref[:a_end].split(',')]
        rest = ref[a_end + 2:]
        cut = max(rest.rfind('. '), rest.rfind('? '))
        title, venue = rest[:cut + (1 if rest[cut] == '?' else 0)].strip(), rest[cut + 2:].strip()
        yrs = re.findall(r'(?<![\d(])((?:19|20)\d{2})(?![\d)])', re.sub(r'\s*\([^)]*\)\s*$', '', venue))
        year = yrs[-1] if yrs else ''
        if key in inits and inits[key][1] != year:
            warn(f'bib {key}: year {year!r} in NEW_REFERENCES.md vs {inits[key][1]} in the manuscript list')
        fields = {}
        names, _ = inits.get(key, ([], None))
        if key not in inits:
            warn(f'bib {key}: not in the manuscript reference list; authors without initials')
        ini = [initials_for(names, ix, a) for ix, a in enumerate(authors)]
        miss = sum(1 for x in ini if not x)
        if names and miss:
            warn(f'bib {key}: no initials for {miss} of {len(authors)} authors (manuscript list uses "et al.")')
        fields['author'] = ' and '.join(bib_author(a, x) for a, x in zip(authors, ini))
        fields['title'] = '{' + title + '}'
        v = re.sub(r'\s*\((LNCS|[^)]*)\)\s*$', '', venue)
        v = re.sub(r',?\s*\d{4}\s*$', '', v).strip()
        v = re.sub(r'\s+' + year + r'\s+', ' ', v) if year else v
        vol = re.search(r'\s(\d+)\((\d+)\)(?::(\d+)[–-](\d+))?,?$', v)
        if vol:
            fields['volume'], fields['number'] = vol.group(1), vol.group(2)
            if vol.group(3):
                fields['pages'] = f'{vol.group(3)}--{vol.group(4)}'
            v = v[:vol.start()].strip()
        etype = 'inproceedings'
        if v in JOURNALS or vol:
            etype = 'article'
            fields['journal'] = JOURNALS.get(v, v)
            if v not in JOURNALS:
                warn(f'bib {key}: journal "{v}" not in the expansion table; used as is')
        elif v.lower() == 'springer':
            etype = 'book'
            fields['publisher'] = 'Springer'
        else:
            name = None
            for acr in sorted(CONFS, key=len, reverse=True):
                if v.startswith(acr):
                    tail = v[len(acr):].strip()
                    name = CONFS[acr] + (f', {tail}' if tail else '')
                    break
            if not name:
                warn(f'bib {key}: venue "{v}" not in the expansion table; used as is')
                name = v
            fields['booktitle'] = name
        fields['year'] = year
        dm = re.match(r'^(10\.\S+)', doi)
        if dm:
            fields['doi'] = dm.group(1)
        am = re.search(r'arxiv(?:\.org/abs/|:)(\d{4}\.\d{4,5})', doi, re.I)
        if am:
            fields['eprint'], fields['archivePrefix'] = am.group(1), 'arXiv'
            if not dm:
                fields['url'] = f'https://arxiv.org/abs/{am.group(1)}'
        if not dm and not am:
            warn(f'bib {key}: no DOI or arXiv id')
        body = ',\n'.join(f'  {k} = {{{val}}}' for k, val in fields.items() if val)
        out[key] = f'@{etype}{{{key},\n{body}\n}}'
    return out


# ----------------------------------------------------------------------------------------------- documents
MACROS = r"""\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{textcomp}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs,tabularx,array}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{positioning,arrows.meta}
\usepackage{url}
\usepackage[authoryear,round]{natbib}
\graphicspath{{./}{figures/}{../../figures/}}
% [[...]] placeholders of the Markdown source: visible in red until filled in
\DeclareRobustCommand{\pending}[1]{\textcolor{red}{[\,#1\,]}}
"""

STUBS = r"""% ---- stubs for svjour3-only commands (compile check only) ----
\setlength{\textwidth}{119mm}\setlength{\oddsidemargin}{\dimexpr(\paperwidth-\textwidth)/2-1in\relax}
\setlength{\evensidemargin}{\oddsidemargin}
\newcommand{\journalname}[1]{}
\newcommand{\institute}[1]{}
\newcommand{\email}[1]{}
\newcommand{\smartqed}{}
\newcommand{\keywords}[1]{\par\smallskip\noindent{\def\and{\unskip~$\cdot$~}\textbf{Keywords:} #1}}
"""


def document(d, check, have_kind_fig):
    title = inline(d['title'])
    authors = r'\pending{' + inline(d['authors']) + '}' if d['authors'] else r'\pending{AUTHORS}'
    head = ['%% Generated by md2svjour.py from journal/manuscript/R1_emse.md -- edit the Markdown, then regenerate.',
            '%% Do not edit by hand: changes are overwritten on the next run.']
    if d['note']:
        head.append('%% Source note: ' + d['note'].strip('*').replace('…', '...'))
    if check:
        head += [r'\documentclass[10pt]{article}', MACROS, STUBS]
    else:
        head += [r'\documentclass[smallextended]{svjour3}', r'\smartqed', MACROS, r'\journalname{Empirical Software Engineering}']
    head += [r'\begin{document}', '', r'\title{' + title + '}', r'\author{' + authors + '}',
             r'\institute{\pending{AUTHORS: affiliations and e-mail addresses}}',
             r'\date{Received: date / Accepted: date}' if not check else r'\date{}', r'\maketitle', '',
             r'\begin{abstract}', '\n\\par\n'.join(d['abstract'])]
    if d['keywords']:
        head.append(r'\keywords{' + ' \\and '.join(inline(k) for k in d['keywords']) + '}')
    head += [r'\end{abstract}', '']
    body = list(d['body'])
    if have_kind_fig:
        body.append(r'% fig_kind_direction.pdf is referenced by the manuscript')
    tail = ['', r'\IfFileExists{spbasic.bst}{\bibliographystyle{spbasic}}{\bibliographystyle{plainnat}}',
            r'\bibliography{references_emse}', '', r'\end{document}', '']
    tex = '\n'.join(head + body + tail)
    return re.sub(r'\n{3,}', '\n\n', tex)


# ----------------------------------------------------------------------------------------------- checks
def static_checks(tex, bibkeys):
    probs = []
    body = re.sub(r'\\begin\{verbatim\}.*?\\end\{verbatim\}', '', tex, flags=re.S)
    nocomment = '\n'.join(re.sub(r'(?<!\\)%.*$', '', l) for l in body.splitlines())
    depth, line = 0, 1
    for k, ch in enumerate(nocomment):
        if ch == '\n':
            line += 1
        if ch in '{}' and k > 0 and nocomment[k - 1] == '\\' and not (k > 1 and nocomment[k - 2] == '\\'):
            continue
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth < 0:
                probs.append(f'line {line}: unmatched }}')
                depth = 0
        if ch == '\n' and depth and nocomment[k - 1:k + 1] == '\n\n':
            pass
    if depth:
        probs.append(f'{depth} unclosed {{ at end of file')
    stack = []
    for m in re.finditer(r'\\(begin|end)\{([^}]+)\}', nocomment):
        ln = nocomment.count('\n', 0, m.start()) + 1
        if m.group(1) == 'begin':
            stack.append((m.group(2), ln))
        elif not stack or stack[-1][0] != m.group(2):
            probs.append(f'line {ln}: \\end{{{m.group(2)}}} does not match {stack[-1] if stack else "nothing"}')
        else:
            stack.pop()
    for env, ln in stack:
        probs.append(f'line {ln}: \\begin{{{env}}} never closed')
    for m in re.finditer(r'\\begin\{(tabularx?)\}(?:\{[^}]*\})?\{(.*?)\}\n(.*?)\\end\{\1\}', nocomment, re.S):
        spec = re.sub(r'>\{[^}]*\}|@\{\}', '', m.group(2))
        ncol = len(re.findall(r'[lcrXp]', spec))
        for row in m.group(3).split('\\\\'):
            row = row.strip()
            if not row or row.startswith('\\toprule') and row.count('&') == 0 or row in ('\\midrule', '\\bottomrule'):
                continue
            row = re.sub(r'\\(top|mid|bottom)rule', '', row)
            amp = len(re.findall(r'(?<!\\)&', row))
            if row.strip() and amp != ncol - 1:
                probs.append(f'table row with {amp + 1} cells for {ncol} columns: {row[:50]!r}')
    used = set()
    for m in re.finditer(r'\\cite\w*\{([^}]+)\}', tex):
        used.update(k.strip() for k in m.group(1).split(','))
    undefined = sorted(used - bibkeys)
    bad = sorted({c for c in tex if ord(c) > 127 and not unicodedata.category(c).startswith('L')} |
                 {c for c in tex if ord(c) > 0x17F})
    return probs, undefined, bad, used


def run(cmd, cwd, env=None):
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, errors='replace', timeout=300)
        return p.returncode, p.stdout + p.stderr
    except FileNotFoundError:
        return 127, f'{cmd[0]}: not found'
    except subprocess.TimeoutExpired:
        return 124, f'{cmd[0]}: timeout'


def compile_check(outdir, tex, bibkeys):
    build = outdir / 'build'
    build.mkdir(exist_ok=True)
    env = dict(os.environ, BIBINPUTS=f'{outdir}{os.pathsep}', TEXINPUTS=f'{outdir}{os.pathsep}')
    print('\n== compile check (article substitute for svjour3) ==')
    probs, undefined, bad, used = static_checks(tex, bibkeys)
    print(f'static: {len(probs)} structural problem(s)')
    for p in probs:
        print('  -', p)
    print(f'static: citation keys used {len(used)}, missing from references_emse.bib: {undefined or "none"}')
    print(f'static: non-letter non-ASCII characters left in main_check.tex: {"".join(bad) or "none"}')
    rc, log = run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', '-output-directory', str(build), 'main_check.tex'],
                  outdir, env)
    if rc != 0 and re.search(r"can't find the format file|latex\.ltx|Emergency stop.*\n.*\*\*\* \(job aborted, no legal \\end found\)", log):
        print('pdflatex: NOT RUN -- this TeX installation has no LaTeX kernel (pdflatex.fmt / latex.ltx missing; '
              'only plain pdfTeX is installed). Install the TeX Live LaTeX packages or build on Overleaf.')
        # bibtex alone still works: synthetic aux with the citations, plain.bst
        aux = build / 'bibonly.aux'
        aux.write_text(''.join(f'\\citation{{{k}}}\n' for k in sorted(used)) +
                       '\\bibstyle{plain}\n\\bibdata{references_emse}\n', encoding='utf-8')
        rc2, blog = run(['bibtex', 'bibonly'], build, env)
        errs = [l for l in blog.splitlines() if re.search(r"error|I didn't find|Warning--", l, re.I)]
        print(f'bibtex (plain.bst, synthetic aux): exit {rc2}; {len(errs)} error/warning line(s)')
        for l in errs:
            print('  -', l)
        return 2 if probs or undefined else 1
    passes = [log]
    rcb, blog = run(['bibtex', 'main_check'], build, env)
    for _ in range(2):
        rc, log = run(['pdflatex', '-interaction=nonstopmode', '-output-directory', str(build), 'main_check.tex'], outdir, env)
        passes.append(log)
    full = (build / 'main_check.log').read_text(errors='replace') if (build / 'main_check.log').exists() else log
    errors = re.findall(r'^! .*$', full, re.M)
    undef = sorted(set(re.findall(r"Citation `([^']+)' .*undefined", full)))
    overfull = re.findall(r'^Overfull \\hbox \(([\d.]+)pt too wide\).*?lines? (\d+)', full, re.M)
    underfull = len(re.findall(r'^Underfull', full, re.M))
    other = sorted(set(re.findall(r'^(?:LaTeX|Package \w+) Warning: (.*)$', full, re.M)))
    pages = re.search(r'Output written on .*?\((\d+) pages?', full)
    print(f'pdflatex: exit {rc}; pages {pages.group(1) if pages else "?"}; errors {len(errors)}')
    for e in errors:
        print('  !', e)
    print(f'bibtex: exit {rcb}; ' + '; '.join(l for l in blog.splitlines() if re.search(r'Warning|error', l, re.I)) or 'bibtex: ok')
    print(f'undefined citations: {undef or "none"}')
    print(f'overfull hboxes: {len(overfull)}' + ''.join(f'\n  - {w}pt at line {ln}' for w, ln in overfull))
    print(f'underfull boxes: {underfull}')
    for w in other:
        print('  warning:', w)
    return 0 if not errors and not undef else 2


# ----------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--src', type=Path, default=DEF_SRC)
    ap.add_argument('--newrefs', type=Path, default=DEF_NEWREF)
    ap.add_argument('--bib', type=Path, default=DEF_BIB)
    ap.add_argument('--out', type=Path, default=HERE)
    ap.add_argument('--check', action='store_true', help='also write main_check.tex (article) and compile it')
    ap.add_argument('--cite', default='citep', help='citation command for [Key] (default citep; e.g. cite)')
    a = ap.parse_args()
    global CITE_CMD, CITE_IN_PAREN
    CITE_CMD = a.cite
    CITE_IN_PAREN = 'citealp' if a.cite == 'citep' else a.cite
    md = a.src.read_text(encoding='utf-8')
    a.out.mkdir(parents=True, exist_ok=True)
    d = convert(md, a.out)
    have_kind_fig = 'fig_kind_direction' in md
    if have_kind_fig:
        if KIND_FIG.exists():
            shutil.copy2(KIND_FIG, a.out / KIND_FIG.name)
        d['body'] += [r'\begin{figure}[tbp]', r'\centering', r'\includegraphics[width=\linewidth]{fig_kind_direction.pdf}',
                      r'\caption{Share of divergences repaired in the contract, by divergence kind.}', r'\end{figure}']
    # bibliography
    old = parse_bib(a.bib.read_text(encoding='utf-8'))
    new = new_entries(a.newrefs.read_text(encoding='utf-8'), md)
    for k in set(old) & set(new):
        warn(f'bib {k}: in both references.bib and NEW_REFERENCES.md; references.bib entry used')
    entries, missing = [], []
    for k in CITED:
        if k in old:
            entries.append(old[k])
        elif k in new:
            entries.append(new[k])
        else:
            missing.append(k)
    for k in sorted(set(new) - set(CITED)):
        warn(f'bib {k}: listed in NEW_REFERENCES.md but never cited; not written')
    listed_not_cited = sorted(d['ref_keys_listed'] - set(CITED))
    if listed_not_cited:
        warn(f'keys in the manuscript reference list but not cited in the text: {listed_not_cited}')
    cited_not_listed = sorted(set(CITED) - d['ref_keys_listed'])
    if cited_not_listed:
        warn(f'keys cited in the text but missing from the manuscript reference list: {cited_not_listed}')
    if missing:
        warn(f'cited keys with no bibliography source (will be undefined): {missing}')
    bib = ('% Generated by md2svjour.py: cited entries of 10_paper/references.bib (verbatim) and entries built from\n'
           '% journal/manuscript/NEW_REFERENCES.md. Do not edit by hand -- fix the sources and regenerate.\n\n'
           + '\n\n'.join(entries) + '\n')
    (a.out / 'references_emse.bib').write_text(bib, encoding='utf-8')
    tex = document(d, False, have_kind_fig)
    (a.out / 'main.tex').write_text(tex, encoding='utf-8')
    print(f'wrote {a.out / "main.tex"} ({len(tex.splitlines())} lines), references_emse.bib ({len(entries)} entries), '
          f'figures: {", ".join(f + ".tex" for f in d["figs"].values()) or "none"}')
    rc = 0
    if a.check:
        ctex = document(d, True, have_kind_fig)
        (a.out / 'main_check.tex').write_text(ctex, encoding='utf-8')
        rc = compile_check(a.out, ctex, set(parse_bib(bib)))
    if WARN:
        print(f'\nconverter notes ({len(WARN)}):')
        for w in WARN:
            print('  -', w)
    sys.exit(rc)


if __name__ == '__main__':
    main()
