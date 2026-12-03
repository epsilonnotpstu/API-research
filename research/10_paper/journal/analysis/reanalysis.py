"""Journal re-analysis, step 2 (post hoc, NOT pre-registered; reported as such). Input: items.csv from build_dataset.py.
Analyses (GPT final kinds primary, Claude final kinds as a check):
  A. Per-sample 2x2 (kind x direction), Haldane-corrected log-OR and SE; DerSimonian-Laird random-effects pooled OR, tau^2, I^2.
  B. Mantel-Haenszel pooled OR across samples (fixed effect).
  C. Repository-cluster bootstrap (resample repositories within each sample, 5,000 reps, seed 20261203) for the pooled
     risk difference P(SPEC|DELIBERATE) - P(SPEC|ACCIDENTAL) and the pooled log-OR.
  D. BOTH sensitivity: the single BOTH item counted as SPEC, then as IMPL.
  E. Trivial textual baseline: does the proposition mention a server error / exception (5xx, 500, exception, panic, null pointer,
     stack trace, internal server error)? Rule 'mention -> IMPL else SPEC' vs kind rule 'ACCIDENTAL -> IMPL, DELIBERATE -> SPEC';
     accuracy and macro-F1 on decided items, plus the kind association WITHIN items without such a mention.
Run: /usr/bin/python3 -I -B reanalysis.py > reanalysis_output.txt"""
import csv, math, random, re, collections
from pathlib import Path

D = list(csv.DictReader(open(Path(__file__).with_name('items.csv'), encoding='utf-8')))
SAMPLES = ['X_E7', 'W_T47', 'V_E10', 'U_E12', 'Q_E13']
ERR = re.compile(r'\b(5\d\d|5xx|internal server error|exception|panic|null ?pointer|npe|stack ?trace|unhandled|crash)', re.I)


def tab(rows, k='gpt_kind'):
    dS = sum(r[k] == 'DELIBERATE' and r['direction'] == 'SPEC' for r in rows); dN = sum(r[k] == 'DELIBERATE' and r['direction'] in ('SPEC', 'IMPL') for r in rows)
    aS = sum(r[k] == 'ACCIDENTAL' and r['direction'] == 'SPEC' for r in rows); aN = sum(r[k] == 'ACCIDENTAL' and r['direction'] in ('SPEC', 'IMPL') for r in rows)
    return dS, dN, aS, aN


def logor(t):
    dS, dN, aS, aN = t; a, b, c, d = dS + .5, dN - dS + .5, aS + .5, aN - aS + .5
    return math.log(a * d / (b * c)), math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)


def dl(ts):
    ys = [logor(t) for t in ts]; w = [1 / s ** 2 for _, s in ys]
    yf = sum(wi * y for wi, (y, _) in zip(w, ys)) / sum(w)
    Q = sum(wi * (y - yf) ** 2 for wi, (y, _) in zip(w, ys)); df = len(ys) - 1
    C = sum(w) - sum(wi ** 2 for wi in w) / sum(w); tau2 = max(0.0, (Q - df) / C) if C > 0 else 0.0
    wr = [1 / (s ** 2 + tau2) for _, s in ys]; yr = sum(wi * y for wi, (y, _) in zip(wr, ys)) / sum(wr); se = math.sqrt(1 / sum(wr))
    I2 = max(0.0, (Q - df) / Q) if Q > 0 else 0.0
    return yr, se, tau2, I2, Q


def mh(ts):
    num = sum(dS * (aN - aS) / (dN + aN) for dS, dN, aS, aN in ts if dN + aN)
    den = sum((dN - dS) * aS / (dN + aN) for dS, dN, aS, aN in ts if dN + aN)
    return num / den if den else float('inf')


def boot(k, reps=5000, seed=20261203):
    rng = random.Random(seed); rds, lors = [], []
    by = {s: collections.defaultdict(list) for s in SAMPLES}
    for r in D: by[r['sample']][r['repo']].append(r)
    for _ in range(reps):
        rows = []
        for s in SAMPLES:
            repos = sorted(by[s]); rows += [x for rp in (rng.choice(repos) for _ in repos) for x in by[s][rp]]
        dS, dN, aS, aN = tab(rows, k)
        if dN and aN: rds.append(dS / dN - aS / aN); lors.append(logor((dS, dN, aS, aN))[0])
    rds.sort(); lors.sort(); q = lambda v, p: v[int(p * (len(v) - 1))]
    return (q(rds, .025), q(rds, .975)), (math.exp(q(lors, .025)), math.exp(q(lors, .975)))


def f1(pred, rows):
    dec = [r for r in rows if r['direction'] in ('SPEC', 'IMPL')]
    out = []
    for c in ('SPEC', 'IMPL'):
        tp = sum(pred(r) == c and r['direction'] == c for r in dec); fp = sum(pred(r) == c and r['direction'] != c for r in dec)
        fn = sum(pred(r) != c and r['direction'] == c for r in dec)
        p = tp / (tp + fp) if tp + fp else 0; rc = tp / (tp + fn) if tp + fn else 0; out.append(2 * p * rc / (p + rc) if p + rc else 0)
    acc = sum(pred(r) == r['direction'] for r in dec) / len(dec)
    return sum(out) / 2, acc


def main():
    print('POST-HOC JOURNAL RE-ANALYSIS (not pre-registered). n =', len(D), 'items;', len({r['repo'] for r in D}), 'repos;', len({r['cluster'] for r in D}), 'fix clusters')
    for k in ('gpt_kind', 'claude_kind'):
        print(f'\n== kinds: {k}')
        ts = []
        for s in SAMPLES:
            rr = [r for r in D if r['sample'] == s]; t = tab(rr, k); ts.append(t); y, se = logor(t)
            print(f'   {s}: DELIB->SPEC {t[0]}/{t[1]}  ACCID->SPEC {t[2]}/{t[3]}  OR(Haldane) {math.exp(y):.1f} [{math.exp(y-1.96*se):.1f}, {math.exp(y+1.96*se):.1f}]')
        yr, se, tau2, I2, Q = dl(ts)
        print(f'   A. random-effects pooled OR {math.exp(yr):.1f} [{math.exp(yr-1.96*se):.1f}, {math.exp(yr+1.96*se):.1f}]; tau^2 {tau2:.3f}; I^2 {100*I2:.0f}%; Q {Q:.2f} (df {len(ts)-1})')
        print(f'   B. Mantel-Haenszel pooled OR {mh(ts):.1f}')
        tot = tab(D, k); print(f'   pooled table: {tot[0]}/{tot[1]} vs {tot[2]}/{tot[3]}; risk difference {tot[0]/tot[1]-tot[2]/tot[3]:.3f}')
        (rlo, rhi), (olo, ohi) = boot(k)
        print(f'   C. repo-cluster bootstrap (within sample): RD 95% [{rlo:.3f}, {rhi:.3f}]; OR(Haldane) 95% [{olo:.1f}, {ohi:.1f}]')
    print('\n== D. BOTH sensitivity (GPT kinds)')
    both = [r for r in D if r['direction'] == 'BOTH']; print(f'   BOTH items: {len(both)} ({[(r["sample"], r["gpt_kind"]) for r in both]})')
    for as_ in ('SPEC', 'IMPL'):
        rows = [dict(r, direction=as_) if r['direction'] == 'BOTH' else r for r in D]; t = tab(rows)
        print(f'   BOTH counted as {as_}: {t[0]}/{t[1]} vs {t[2]}/{t[3]}')
    print('\n== E. trivial textual baseline (proposition mentions server error / exception)')
    has = sum(bool(ERR.search(r['proposition'])) for r in D); print(f'   items with a mention: {has}/{len(D)}')
    for k in ('gpt_kind', 'claude_kind'):
        kd = [r for r in D if r[k] in ('DELIBERATE', 'ACCIDENTAL')]
        ct = collections.Counter((r[k], bool(ERR.search(r['proposition']))) for r in kd)
        print(f'   {k} x mention: ' + ', '.join(f'{a}/{"err" if b else "no-err"} {v}' for (a, b), v in sorted(ct.items())))
        m_kind, a_kind = f1(lambda r: 'IMPL' if r[k] == 'ACCIDENTAL' else 'SPEC', kd)
        m_txt, a_txt = f1(lambda r: 'IMPL' if ERR.search(r['proposition']) else 'SPEC', kd)
        print(f'   on {len(kd)} kind-decided items: kind rule macro-F1 {m_kind:.3f} acc {a_kind:.3f} | text baseline macro-F1 {m_txt:.3f} acc {a_txt:.3f}')
        noerr = [r for r in kd if not ERR.search(r['proposition'])]; t = tab(noerr, k); y, se = logor(t)
        print(f'   kind association WITHOUT any error mention: {t[0]}/{t[1]} vs {t[2]}/{t[3]}; OR(Haldane) {math.exp(y):.1f} [{math.exp(y-1.96*se):.1f}, {math.exp(y+1.96*se):.1f}]')


if __name__ == '__main__':
    main()
