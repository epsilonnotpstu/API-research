"""Journal re-analysis, step 3 (POST HOC, NOT pre-registered; answers REVIEW_3_P05 M2, M4, M5). Input: items.csv, type_taxonomy.csv,
forced-choice direction labels (E2_labelling/e10_m1f F1 [F2 check], e12_m1f F3, e13_m1f F4), E14 direction-blind kinds
(E2_labelling/e14_code_b*/codes_K7.csv, codes_K8.csv; final = K7 if K7 == K8 else UNCLEAR; E14 primary set = J3 match SAME and writer not NONE,
as in E14_blindall/score_e14.py). Stdlib only; deterministic seeds.
  1. Kind x direction within an a-priori coarse divergence type (type_taxonomy.csv, written from label text before any direction tabulation):
     per-type tables, Mantel-Haenszel OR (Robins-Breslow-Greenland CI), MH risk difference, exact stratified conditional test;
     LOO accuracy / log-loss of smoothed lookup models: type, kind, type+kind (and the same with the miner's fine mismatch_type).
  2. Kind x direction within the forced-choice LLM's predicted class (S3-S5), disagreements, MH OR, LOO gain of kind given LLM.
  3. Repository bootstrap pooled ACROSS samples (36 repos, 10,000 resamples, seed 1): item- and fix-level RD, OR(Haldane), MH OR/RD by sample;
     GPT, Claude and E14 kinds; next to the per-sample DerSimonian-Laird meta-analysis.
  4. Counter-examples (GPT kinds): DELIBERATE->IMPL and ACCIDENTAL->SPEC -> counterexamples.csv, tabulated by coarse type and contract kind.
Run: /usr/bin/python3 -I -B incremental.py > incremental_output.txt"""
import csv, math, random, re, sys, collections
from pathlib import Path

csv.field_size_limit(sys.maxsize)
HERE = Path(__file__).resolve().parent
E = HERE.parents[2] / '08_experiments' / 'E2_labelling'
SAMPLES = ['X_E7', 'W_T47', 'V_E10', 'U_E12', 'Q_E13']
DEC = ('SPEC', 'IMPL'); KINDS = ('DELIBERATE', 'ACCIDENTAL')
RULE = {'DELIBERATE': 'SPEC', 'ACCIDENTAL': 'IMPL'}
REPS, SEED = 10000, 1

D = list(csv.DictReader(open(HERE / 'items.csv', encoding='utf-8')))
TAX = {r['mismatch_type']: r for r in csv.DictReader(open(HERE / 'type_taxonomy.csv', encoding='utf-8'))}
for r in D:
    r['ctype'] = TAX[r['mismatch_type']]['coarse_type']; r['side'] = TAX[r['mismatch_type']]['side']


def rd(p):
    return {r['item_id'].strip(): r for r in csv.DictReader(open(p, newline='', encoding='utf-8-sig'))}


def merged(pattern, name):
    d = {}
    for b in sorted(E.glob(pattern)):
        if (b / name).exists(): d.update(rd(b / name))
    return d


# ---------- external labels ----------
def lab(pkg, n):
    return {i: v['L1'].strip().upper() for i, v in rd(E / pkg / f'labels_{n}.csv').items()}


LLM = {**lab('e10_m1f', 'F1'), **lab('e12_m1f', 'F3'), **lab('e13_m1f', 'F4')}
LLM_F2 = {**lab('e10_m1f', 'F2'), **lab('e12_m1f', 'F3'), **lab('e13_m1f', 'F4')}
K7, K8 = merged('e14_code_b*', 'codes_K7.csv'), merged('e14_code_b*', 'codes_K8.csv')
J3 = rd(E / 'e14_match' / 'match_J3.csv'); W3 = merged('e14_write_b*', 'props_W3.csv')


def e14kind(i):
    x = (K7.get(i, {}).get('divergence_kind') or '').strip().upper(); y = (K8.get(i, {}).get('divergence_kind') or '').strip().upper()
    return x if x == y and x in KINDS else 'UNCLEAR'


for r in D:
    i = r['item_id']; r['llm'] = LLM.get(i, ''); r['llm_f2'] = LLM_F2.get(i, '')
    same = (J3.get(i, {}).get('match') or '').strip().upper() == 'SAME' and (W3.get(i, {}).get('proposition') or '').strip().upper() not in ('', 'NONE')
    r['e14_kind'] = e14kind(i) if same else ''  # only the E14 primary (J3 = SAME) set carries a kind for the SAME divergence


# ---------- small statistics ----------
def tab(rows, k='gpt_kind'):
    dS = sum(r[k] == 'DELIBERATE' and r['direction'] == 'SPEC' for r in rows); dN = sum(r[k] == 'DELIBERATE' and r['direction'] in DEC for r in rows)
    aS = sum(r[k] == 'ACCIDENTAL' and r['direction'] == 'SPEC' for r in rows); aN = sum(r[k] == 'ACCIDENTAL' and r['direction'] in DEC for r in rows)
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
    return yr, se, tau2


def mh(ts):
    """Mantel-Haenszel OR with Robins-Breslow-Greenland 95% CI, and MH risk difference. ts: list of (dS, dN, aS, aN)."""
    R = S = PR = PS_QR = QS = 0.0; rn = rd_ = 0.0
    for dS, dN, aS, aN in ts:
        n = dN + aN
        if not dN or not aN: continue
        a, b, c, d = dS, dN - dS, aS, aN - aS
        r, s = a * d / n, b * c / n; P, Qq = (a + d) / n, (b + c) / n
        R += r; S += s; PR += P * r; PS_QR += P * s + Qq * r; QS += Qq * s
        rn += (a * aN - c * dN) / n; rd_ += dN * aN / n
    orr = R / S if S else float('inf')
    if R and S:
        v = PR / (2 * R * R) + PS_QR / (2 * R * S) + QS / (2 * S * S); ci = (math.exp(math.log(orr) - 1.96 * math.sqrt(v)), math.exp(math.log(orr) + 1.96 * math.sqrt(v)))
    else:
        ci = (float('nan'), float('nan'))
    return orr, ci, (rn / rd_ if rd_ else float('nan'))


def exact_strat(ts):
    """Exact conditional test of no kind-direction association, stratified (convolution of per-stratum hypergeometrics of a = DELIB&SPEC).
    Returns observed sum, one-sided p (association in the claimed direction), two-sided p (sum of probs <= observed)."""
    dist = {0: 1.0}; obs = 0
    for dS, dN, aS, aN in ts:
        if not dN or not aN: continue
        m = dS + aS; n = dN + aN; obs += dS
        lo, hi = max(0, m - aN), min(dN, m); tot = math.comb(n, m)
        pmf = {x: math.comb(dN, x) * math.comb(aN, m - x) / tot for x in range(lo, hi + 1)}
        new = collections.defaultdict(float)
        for s, p in dist.items():
            for x, q in pmf.items(): new[s + x] += p * q
        dist = new
    p1 = sum(p for s, p in dist.items() if s >= obs); po = dist.get(obs, 0.0)
    p2 = sum(p for p in dist.values() if p <= po * (1 + 1e-7))
    return obs, min(1.0, p1), min(1.0, p2)


def fmt_or(x):
    return 'inf' if x == float('inf') else f'{x:.1f}'


def pct(v, p):
    v = sorted(v); return v[int(p * (len(v) - 1))]


# ---------- LOO smoothed lookup models ----------
def loo_models(rows, feats, alpha=1.0):
    """rows: items with direction in DEC. feats: dict name -> spec. spec = ('cell', keyfn, parent_name or None) | ('nb', [keyfn, ...]).
    Returns name -> list of LOO P(SPEC) per row. Cell models are smoothed toward the parent model's LOO prediction (or the LOO global rate)."""
    y = [r['direction'] == 'SPEC' for r in rows]; N = len(rows); out = {}
    tot_s = sum(y)
    glob = [(tot_s - yi + alpha * .5) / (N - 1 + alpha) for yi in y]
    out['null'] = glob
    for name, spec in feats.items():
        if spec[0] == 'cell':
            _, kf, parent = spec; keys = [kf(r) for r in rows]
            cn = collections.Counter(keys); cs = collections.Counter(k for k, yi in zip(keys, y) if yi)
            base = out[parent] if parent else glob
            out[name] = [(cs[k] - yi + alpha * b) / (cn[k] - 1 + alpha) for k, yi, b in zip(keys, y, base)]
        else:  # naive Bayes, Laplace(1) with levels counted over the full data
            kfs = spec[1]; keyl = [[kf(r) for r in rows] for kf in kfs]; lev = [len(set(k)) for k in keyl]
            cnt = [collections.Counter((k, yi) for k, yi in zip(kk, y)) for kk in keyl]
            ps = []
            for j in range(N):
                ns = tot_s - y[j]; ni = N - 1 - ns; lp = math.log((ns + 1) / (N + 1)) - math.log((ni + 1) / (N + 1))
                for kk, c, L in zip(keyl, cnt, lev):
                    k = kk[j]; cs_ = c[(k, True)] - (y[j] is True); ci_ = c[(k, False)] - (y[j] is False)
                    lp += math.log((cs_ + 1) / (ns + L)) - math.log((ci_ + 1) / (ni + L))
                ps.append(1 / (1 + math.exp(-lp)))
            out[name] = ps
    return out, y


def loss_acc(p, y):
    ll = [-math.log(max(1e-9, pi if yi else 1 - pi)) for pi, yi in zip(p, y)]
    ac = [(pi >= .5) == yi for pi, yi in zip(p, y)]
    return ll, ac


def loo_majority(rows, kf):
    """Unsmoothed LOO majority-class accuracy of a lookup (cell of size 1 or tie -> LOO global majority)."""
    y = [r['direction'] == 'SPEC' for r in rows]; keys = [kf(r) for r in rows]
    cn = collections.Counter(keys); cs = collections.Counter(k for k, yi in zip(keys, y) if yi); N = len(rows); ts = sum(y); hit = 0
    for k, yi in zip(keys, y):
        n, s = cn[k] - 1, cs[k] - yi; gs = ts - yi
        pred = (s > n - s) if n and s != n - s else (gs >= (N - 1) - gs)
        hit += pred == yi
    return hit / N


def repo_boot_mean_diff(rows, a, b, reps=REPS, seed=SEED):
    """Repository-cluster bootstrap CI of mean(a) - mean(b) over items (a, b per-item values aligned with rows)."""
    by = collections.defaultdict(list)
    for j, r in enumerate(rows): by[r['repo']].append(j)
    repos = sorted(by); rng = random.Random(seed); ds = []
    for _ in range(reps):
        idx = [j for rp in (rng.choice(repos) for _ in repos) for j in by[rp]]
        ds.append(sum(a[j] - b[j] for j in idx) / len(idx))
    return pct(ds, .025), pct(ds, .975)


def loro(rows, strat, label):
    """Leave-one-repository-out sensitivity for a stratified MH OR / exact test. strat(rows) -> list of 2x2 tuples."""
    res = []
    for rp in sorted({r['repo'] for r in rows}):
        ts = strat([r for r in rows if r['repo'] != rp]); o, ci, _ = mh(ts); _, p1, _ = exact_strat(ts); res.append((p1, o, ci, rp))
    res.sort(key=lambda x: -x[0]); p1, o, ci, rp = res[0]
    print(f'   leave-one-repo-out ({len(res)} repos), {label}: OR range {fmt_or(min(x[1] for x in res))}-{fmt_or(max(x[1] for x in res))}; '
          f'weakest when dropping {rp}: OR {fmt_or(o)} [{ci[0]:.1f}, {ci[1]:.1f}], exact one-sided p {p1:.2e}')
    if rp:
        ts = strat([r for r in rows if r['repo'] != rp]); print(f'      tables without {rp}: ' + '; '.join(f'{t[0]}/{t[1]} vs {t[2]}/{t[3]}' for t in ts))


def model_block(rows, kk, label, extra=None):
    """LOO comparison for one kind field kk on rows (decided direction and decided kind)."""
    feats = {
        'type': ('cell', lambda r: r['ctype'], None),
        'fine_type': ('cell', lambda r: r['mismatch_type'], None),
        'kind': ('cell', lambda r: r[kk], None),
        'type+kind (cell->type)': ('cell', lambda r: (r['ctype'], r[kk]), 'type'),
        'type+kind (naive Bayes)': ('nb', [lambda r: r['ctype'], lambda r: r[kk]]),
        'fine+kind (cell->fine)': ('cell', lambda r: (r['mismatch_type'], r[kk]), 'fine_type'),
        'fine+kind (naive Bayes)': ('nb', [lambda r: r['mismatch_type'], lambda r: r[kk]]),
    }
    if extra: feats.update(extra)
    P, y = loo_models(rows, feats)
    print(f'   {label}: n = {len(rows)} items, {len({r["repo"] for r in rows})} repos; base rate SPEC {sum(y)}/{len(y)}')
    print(f'     {"model":30s} LOO-acc  log-loss')
    LL = {}
    for name, p in P.items():
        ll, ac = loss_acc(p, y); LL[name] = (ll, ac)
        print(f'     {name:30s} {sum(ac)/len(ac):.3f}    {sum(ll)/len(ll):.3f}')
    print(f'     unsmoothed LOO majority-class accuracy: fine mismatch_type {loo_majority(rows, lambda r: r["mismatch_type"]):.3f}; '
          f'coarse type {loo_majority(rows, lambda r: r["ctype"]):.3f}; kind {loo_majority(rows, lambda r: r[kk]):.3f}')
    return LL


# ======================================================================
def part1():
    print('\n' + '=' * 100 + '\n1. KIND x DIRECTION WITHIN AN A-PRIORI COARSE DIVERGENCE TYPE (M2)\n' + '=' * 100)
    print('   type_taxonomy.csv (67 miner labels -> 9 coarse types + a 4-level side) was written from the label TEXT ONLY, before any\n'
          '   tabulation of direction by type (honour system; order: taxonomy file written and checked for coverage, then this script).\n'
          '   Disclosure: before writing it the analyst had read REVIEW_3_P05 M2, which states the direction of 7 fine labels\n'
          '   (schema, response_enum, route, security_scope, required_query_parameter all SPEC; resource_scope, request_body all IMPL)\n'
          '   and two per-label tables. Those labels were placed by their names (e.g. resource_scope with the other *scope labels).')
    print('   coarse type counts (all 223):', dict(collections.Counter(r['ctype'] for r in D).most_common()))
    for kk in ('gpt_kind', 'claude_kind'):
        rows = [r for r in D if r['direction'] in DEC and r[kk] in KINDS]
        print(f'\n-- {kk}: {len(rows)} items with decided direction and kind')
        print(f'   {"coarse type":22s} n   P(SPEC)      DELIB->SPEC  ACCID->SPEC   OR(Haldane)')
        ts = []
        for ct in sorted({r['ctype'] for r in rows}, key=lambda c: -sum(r['ctype'] == c for r in rows)):
            g = [r for r in rows if r['ctype'] == ct]; t = tab(g, kk); ts.append(t); ns = sum(r['direction'] == 'SPEC' for r in g)
            y_ = f'{math.exp(logor(t)[0]):.1f}' if t[1] and t[3] else '(one arm empty)'
            print(f'   {ct:22s} {len(g):3d} {ns:3d}/{len(g):<3d}={ns/len(g):.2f}   {t[0]:3d}/{t[1]:<3d}      {t[2]:3d}/{t[3]:<3d}       {y_}')
        orr, ci, mrd = mh(ts); obs, p1, p2 = exact_strat(ts); inf = sum(1 for t in ts if t[1] and t[3])
        crude = tab(rows, kk)
        print(f'   crude: {crude[0]}/{crude[1]} vs {crude[2]}/{crude[3]}; RD {crude[0]/crude[1]-crude[2]/crude[3]:.3f}; OR(Haldane) {math.exp(logor(crude)[0]):.1f}')
        print(f'   MH OR stratified by coarse type ({inf} informative strata): {fmt_or(orr)} [RBG 95% {ci[0]:.1f}, {ci[1]:.1f}]; MH RD {mrd:.3f}')
        print(f'   exact stratified conditional test: sum DELIB&SPEC = {obs}; one-sided p = {p1:.2e}; two-sided p = {p2:.2e}')
        loro(rows, lambda rr: [tab([r for r in rr if r['ctype'] == c], kk) for c in sorted({r['ctype'] for r in rows})], 'MH OR by coarse type')
        ts2 = [tab([r for r in rows if r['side'] == s], kk) for s in sorted({r['side'] for r in rows})]
        o2, c2, r2 = mh(ts2); print(f'   (coarser: MH by side REQUEST/RESPONSE/ENDPOINT/OTHER: OR {fmt_or(o2)} [{c2[0]:.1f}, {c2[1]:.1f}]; RD {r2:.3f})')
        tsf = [tab([r for r in rows if r['mismatch_type'] == m], kk) for m in sorted({r['mismatch_type'] for r in rows})]
        o3, c3, r3 = mh(tsf); _, q1, _ = exact_strat(tsf)
        print(f'   (finer: MH by the miner\'s 67 fine labels, {sum(1 for t in tsf if t[1] and t[3])} informative strata: OR {fmt_or(o3)} [{c3[0]:.1f}, {c3[1]:.1f}]; '
              f'RD {r3:.3f}; exact one-sided p {q1:.2e})')
        # cluster-robust CI for MH-by-type: pooled repo bootstrap
        by = collections.defaultdict(list)
        for r in rows: by[r['repo']].append(r)
        repos = sorted(by); rng = random.Random(SEED); bo, br = [], []
        cts = sorted({r['ctype'] for r in rows})
        for _ in range(REPS):
            rr = [x for rp in (rng.choice(repos) for _ in repos) for x in by[rp]]
            o, _, d_ = mh([tab([x for x in rr if x['ctype'] == c], kk) for c in cts]); bo.append(o); br.append(d_)
        br = [x for x in br if x == x]
        print(f'   MH-by-type with pooled repository bootstrap ({REPS} reps, seed {SEED}): OR 95% [{pct(bo,.025):.1f}, {fmt_or(pct(bo,.975))}] '
              f'(inf in {sum(x == float("inf") for x in bo)} reps); RD 95% [{pct(br,.025):.3f}, {pct(br,.975):.3f}]')
        print('   LOO prediction (smoothed lookup, alpha = 1, shrunk toward the parent model; cell->X = kind cell inside X shrunk to X):')
        LL = model_block(rows, kk, kk)
        for base, comb in (('type', 'type+kind (cell->type)'), ('type', 'type+kind (naive Bayes)'), ('fine_type', 'fine+kind (cell->fine)'), ('kind', 'type+kind (cell->type)')):
            (lb, ab), (lc, ac) = LL[base], LL[comb]
            lo, hi = repo_boot_mean_diff(rows, lb, lc); alo, ahi = repo_boot_mean_diff(rows, [float(x) for x in ac], [float(x) for x in ab])
            print(f'     gain of {comb} over {base}: log-loss {sum(lb)/len(lb)-sum(lc)/len(lc):+.3f} (repo-boot 95% [{lo:+.3f}, {hi:+.3f}]); '
                  f'accuracy {(sum(ac)-sum(ab))/len(ac):+.3f} (95% [{alo:+.3f}, {ahi:+.3f}])')


# ======================================================================
def part2():
    print('\n' + '=' * 100 + '\n2. KIND x DIRECTION CONDITIONAL ON THE FORCED-CHOICE LLM DIRECTION GUESS (M2; S3-S5 = V_E10, U_E12, Q_E13)\n' + '=' * 100)
    nv = [r for r in D if r['sample'] == 'V_E10']
    print('   forced-choice labels: V = F1, U = F3, Q = F4 (the scorers\' primary M1F columns, field L1). '
          f'F2 (second V run) equals F1 on {sum(r["llm"] == r["llm_f2"] for r in nv)}/{len(nv)} V items, so no separate F2 block.')
    for kk in ('gpt_kind', 'claude_kind'):
        for lf in ('llm',):
            rows = [r for r in D if r['direction'] in DEC and r[kk] in KINDS and r[lf] in DEC]
            print(f'\n-- {kk}, LLM field {lf}: {len(rows)} items (decided direction, kind and LLM label)')
            for s in SAMPLES:
                g = [r for r in rows if r['sample'] == s]
                if not g: continue
                agree = sum(RULE[r[kk]] == r[lf] for r in g)
                print(f'   {s}: kind rule == LLM on {agree}/{len(g)}; kind-rule acc {sum(RULE[r[kk]]==r["direction"] for r in g)}/{len(g)}, '
                      f'LLM acc {sum(r[lf]==r["direction"] for r in g)}/{len(g)}')
            ts = []
            for c in DEC:
                g = [r for r in rows if r[lf] == c]; t = tab(g, kk); ts.append(t)
                ys = f'{math.exp(logor(t)[0]):.1f}' if t[1] and t[3] else '(one arm empty)'
                print(f'   LLM says {c}: n {len(g)}; DELIB->SPEC {t[0]}/{t[1]}, ACCID->SPEC {t[2]}/{t[3]}; OR(Haldane) {ys}')
            orr, ci, mrd = mh(ts); obs, p1, p2 = exact_strat(ts)
            print(f'   MH OR across LLM strata {fmt_or(orr)} [RBG {ci[0]:.1f}, {ci[1]:.1f}]; MH RD {mrd:.3f}; exact stratified one-sided p {p1:.2e}, two-sided {p2:.2e}')
            dis = [r for r in rows if RULE[r[kk]] != r[lf]]
            kr = sum(RULE[r[kk]] == r['direction'] for r in dis); lr = len(dis) - kr
            b, c = kr, lr; n = b + c; mc = min(1.0, 2 * sum(math.comb(n, j) for j in range(min(b, c) + 1)) / 2 ** n) if n else 1.0
            print(f'   disagreements kind-rule vs LLM: {len(dis)}/{len(rows)}; kind rule right {kr}, LLM right {lr}; exact McNemar p {mc:.3f}')
            for r in dis:
                print(f'      {r["sample"]} {r["item_id"]} {r["repo"]:22s} {r["cluster"]:18s} kind {r[kk][:5]} LLM {r[lf]} truth {r["direction"]} ({r["ctype"]})')
            kr_fix = collections.Counter(r['cluster'] for r in dis if RULE[r[kk]] == r['direction'])
            lr_fix = collections.Counter(r['cluster'] for r in dis if RULE[r[kk]] != r['direction'])
            print(f'   disagreements by fix: kind right in {len(kr_fix)} fixes {dict(kr_fix)}; LLM right in {len(lr_fix)} fixes')
            strat = lambda rr: [tab([r for r in rr if r[lf] == c], kk) for c in DEC]
            loro(rows, strat, 'MH OR across LLM strata')
            # fix-level: one unit per fix (majority kind and majority LLM label, ties dropped; direction constant within fix)
            fx = []
            g = collections.defaultdict(list)
            for r in rows: g[r['cluster']].append(r)
            for c, rr in g.items():
                ks = collections.Counter(r[kk] for r in rr).most_common(); ls = collections.Counter(r[lf] for r in rr).most_common()
                if (len(ks) > 1 and ks[0][1] == ks[1][1]) or (len(ls) > 1 and ls[0][1] == ls[1][1]): continue
                fx.append({kk: ks[0][0], lf: ls[0][0], 'direction': rr[0]['direction'], 'repo': rr[0]['repo']})
            tsx = strat(fx); o, ci, mr = mh(tsx); _, p1x, _ = exact_strat(tsx)
            print(f'   fix-level ({len(fx)} fixes): LLM SPEC: {tsx[0][0]}/{tsx[0][1]} vs {tsx[0][2]}/{tsx[0][3]}; LLM IMPL: {tsx[1][0]}/{tsx[1][1]} vs {tsx[1][2]}/{tsx[1][3]}; '
                  f'MH OR {fmt_or(o)} [{ci[0]:.1f}, {ci[1]:.1f}]; exact one-sided p {p1x:.2e}')
            extra = {'llm': ('cell', lambda r, lf=lf: r[lf], None), 'llm+kind (cell->llm)': ('cell', lambda r, lf=lf: (r[lf], r[kk]), 'llm'),
                     'llm+type (cell->llm)': ('cell', lambda r, lf=lf: (r[lf], r['ctype']), 'llm'),
                     'llm+type+kind (cell->llm+type)': ('cell', lambda r, lf=lf: (r[lf], r['ctype'], r[kk]), 'llm+type (cell->llm)')}
            P, y = loo_models(rows, {k: v for k, v in [('type', ('cell', lambda r: r['ctype'], None)), ('kind', ('cell', lambda r: r[kk], None))]} | extra)
            print(f'     {"model":32s} LOO-acc  log-loss')
            LL = {}
            for name, p in P.items():
                ll, ac = loss_acc(p, y); LL[name] = (ll, ac); print(f'     {name:32s} {sum(ac)/len(ac):.3f}    {sum(ll)/len(ll):.3f}')
            for base, comb in (('llm', 'llm+kind (cell->llm)'), ('llm+type (cell->llm)', 'llm+type+kind (cell->llm+type)'), ('kind', 'llm+kind (cell->llm)')):
                (lb, ab), (lc, ac) = LL[base], LL[comb]; lo, hi = repo_boot_mean_diff(rows, lb, lc)
                print(f'     gain of {comb} over {base}: log-loss {sum(lb)/len(lb)-sum(lc)/len(lc):+.3f} (repo-boot 95% [{lo:+.3f}, {hi:+.3f}]); '
                      f'accuracy {(sum(ac)-sum(ab))/len(ac):+.3f}')


# ======================================================================
def counts_by_repo(rows, kk, fix=False):
    """repo -> sample -> [dS, dN, aS, aN]; fix-level: one unit per fix cluster (majority kind, ties dropped; direction constant within fix)."""
    units = []
    if fix:
        g = collections.defaultdict(list)
        for r in rows: g[r['cluster']].append(r)
        for c, rr in g.items():
            ks = collections.Counter(r[kk] for r in rr if r[kk] in KINDS).most_common()
            if not ks or (len(ks) > 1 and ks[0][1] == ks[1][1]): continue
            d = rr[0]['direction']
            if d not in DEC: continue
            units.append((rr[0]['repo'], rr[0]['sample'], ks[0][0], d))
    else:
        units = [(r['repo'], r['sample'], r[kk], r['direction']) for r in rows if r[kk] in KINDS and r['direction'] in DEC]
    out = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))
    for rp, s, k, d in units:
        v = out[rp][s]
        if k == 'DELIBERATE': v[0] += d == 'SPEC'; v[1] += 1
        else: v[2] += d == 'SPEC'; v[3] += 1
    return out, len(units)


def stats(per):
    """per: list of (sample -> counts) dicts already resampled; returns RD, OR(Haldane), MH OR, MH RD (by sample)."""
    bys = collections.defaultdict(lambda: [0, 0, 0, 0])
    for d in per:
        for s, v in d.items():
            b = bys[s]; b[0] += v[0]; b[1] += v[1]; b[2] += v[2]; b[3] += v[3]
    T = [sum(b[j] for b in bys.values()) for j in range(4)]
    if not T[1] or not T[3]: return None
    rdv = T[0] / T[1] - T[2] / T[3]; o = math.exp(logor(tuple(T))[0]); mo, _, mr = mh([tuple(b) for b in bys.values()])
    return rdv, o, mo, mr, T, bys


def part3():
    print('\n' + '=' * 100 + f'\n3. REPOSITORY BOOTSTRAP POOLED ACROSS SAMPLES (M4): {REPS} resamples of repositories, seed {SEED};\n'
          '   a repository that occurs in several samples brings all its items (or fixes) from every sample.\n' + '=' * 100)
    rs = collections.defaultdict(set)
    for r in D: rs[r['repo']].add(r['sample'])
    print(f'   repositories {len(rs)}; in more than one sample {sum(len(v) > 1 for v in rs.values())}: '
          + ', '.join(f'{k}({len(v)})' for k, v in sorted(rs.items()) if len(v) > 1))
    print('   no fix commit occurs in more than one sample (149 fix commits = 149 clusters).')
    for kk, lab_ in (('gpt_kind', 'GPT kinds (S1-S5)'), ('claude_kind', 'Claude kinds (S1-S5)'), ('e14_kind', 'E14 direction-blind kinds (S3-S5, J3 = SAME set)')):
        for fix in (False, True):
            per, nunits = counts_by_repo(D, kk, fix); repos = sorted(per)
            pt = stats([per[r] for r in repos]); rdv, o, mo, mr, T, bys = pt
            rng = random.Random(SEED); B = []
            for _ in range(REPS):
                st = stats([per[rng.choice(repos)] for _ in repos])
                if st: B.append(st[:4])
            lvl = 'fix-level' if fix else 'item-level'
            print(f'\n-- {lab_}, {lvl}: {nunits} units, {len(repos)} repos; pooled {T[0]}/{T[1]} vs {T[2]}/{T[3]}  (valid reps {len(B)}/{REPS})')
            for j, nm in enumerate(('RD', 'OR (Haldane, pooled table)', 'MH OR (strata = samples)', 'MH RD (strata = samples)')):
                v = [b[j] for b in B]; est = (rdv, o, mo, mr)[j]
                f = (lambda x: f'{x:.3f}') if 'RD' in nm else fmt_or
                print(f'   {nm:28s} {f(est):>7s}   pooled-repo-boot 95% [{f(pct(v, .025))}, {f(pct(v, .975))}]'
                      + (f'  (inf in {sum(x == float("inf") for x in v)} reps)' if 'MH OR' in nm else ''))
            if not fix and kk != 'e14_kind':
                ts = [tuple(bys[s]) for s in SAMPLES if s in bys]; yr, se, tau2 = dl(ts)
                print(f'   for comparison, per-sample DerSimonian-Laird OR {math.exp(yr):.1f} [{math.exp(yr-1.96*se):.1f}, {math.exp(yr+1.96*se):.1f}], tau^2 {tau2:.3f}')
    print('\n   (reanalysis_output.txt, within-sample repo bootstrap, 5,000 reps: GPT RD [0.618, 0.833], OR [18.9, 204.8]; Claude RD [0.732, 0.906], OR [60.6, 1153.7])')


# ======================================================================
def describe(p):
    p = re.sub(r'\s+', ' ', p).strip()
    return p if len(p) <= 200 else p[:197].rsplit(' ', 1)[0] + ' ...'


def part4():
    print('\n' + '=' * 100 + '\n4. COUNTER-EXAMPLES (M5), GPT final kinds: DELIBERATE -> IMPL and ACCIDENTAL -> SPEC\n' + '=' * 100)
    ce = [r for r in D if (r['gpt_kind'] == 'DELIBERATE' and r['direction'] == 'IMPL') or (r['gpt_kind'] == 'ACCIDENTAL' and r['direction'] == 'SPEC')]
    ce.sort(key=lambda r: (r['gpt_kind'], SAMPLES.index(r['sample']), r['item_id']))
    cols = ['arm', 'sample', 'item_id', 'repo', 'fix_commit', 'direction', 'gpt_kind', 'claude_kind', 'e14_kind', 'coarse_type', 'mismatch_type',
            'contract_kind', 'confidence', 'description']
    with open(HERE / 'counterexamples.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(cols)
        for r in ce:
            w.writerow([f'{r["gpt_kind"]}->{r["direction"]}', r['sample'], r['item_id'], r['repo'], r['fix_commit'][:12], r['direction'], r['gpt_kind'],
                        r['claude_kind'], r['e14_kind'], r['ctype'], r['mismatch_type'], r['contract_kind'], r['confidence'], describe(r['proposition'])])
    print('   description = the miner\'s proposition, whitespace-normalised and truncated to 200 characters (no new judgement).')
    for arm, k, d in (('DELIBERATE -> IMPL', 'DELIBERATE', 'IMPL'), ('ACCIDENTAL -> SPEC', 'ACCIDENTAL', 'SPEC')):
        g = [r for r in ce if r['gpt_kind'] == k]; den = [r for r in D if r['gpt_kind'] == k and r['direction'] in DEC]
        print(f'\n-- {arm}: {len(g)} of {len(den)} {k} items; fixes {len({r["cluster"] for r in g})}; repos {len({r["repo"] for r in g})}')
        for fld, nm in (('ctype', 'coarse type'), ('contract_kind', 'contract kind'), ('confidence', 'miner confidence'), ('sample', 'sample'), ('claude_kind', 'Claude kind')):
            c = collections.Counter(r[fld] for r in g); cd = collections.Counter(r[fld] for r in den)
            print(f'   by {nm}: ' + ', '.join(f'{v}: {c[v]}/{cd[v]}' for v in sorted(cd, key=lambda v: -cd[v])))
        fc = collections.Counter(r['cluster'] for r in g).most_common(3); rc = collections.Counter(r['repo'] for r in g).most_common(4)
        print(f'   largest fix clusters: {fc}; repos: {rc}')
        e = [r for r in g if r['e14_kind']]; print(f'   E14 direction-blind kind (J3 = SAME items only): {dict(collections.Counter(r["e14_kind"] for r in e))} of {len(e)}')
        for r in g:
            print(f'      {r["sample"]:6s} {r["item_id"]} {r["repo"]:22s} {r["ctype"]:20s} {r["mismatch_type"]:24s} {r["contract_kind"]:15s} c{r["confidence"]} | {describe(r["proposition"])[:110]}')
    # confidence of keys overall, as context (M3)
    for k in KINDS:
        for d in DEC:
            g = [r for r in D if r['gpt_kind'] == k and r['direction'] == d]
            if g: print(f'   miner confidence 2 share, {k}->{d}: {sum(r["confidence"] == "2" for r in g)}/{len(g)}')


def main():
    print('POST-HOC INCREMENTAL-VALIDITY AND POOLED-CLUSTERING ANALYSES (not pre-registered; answers REVIEW_3_P05 M2, M4, M5).')
    print(f'n = {len(D)} items; {len({r["repo"] for r in D})} repos; {len({r["cluster"] for r in D})} fix clusters; forced-choice LLM labels for '
          f'{sum(r["llm"] in DEC for r in D)} items; E14 J3=SAME items with a decided E14 kind {sum(r["e14_kind"] in KINDS for r in D)}.')
    part1(); part2(); part3(); part4()


if __name__ == '__main__':
    main()
