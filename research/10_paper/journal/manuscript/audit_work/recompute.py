"""Independent recomputation (auditor P03) from items.csv. Read-only; prints to stdout."""
import csv, math, collections, statistics
from pathlib import Path
A = Path(__file__).resolve().parents[2] / 'analysis'
D = list(csv.DictReader(open(A / 'items.csv', encoding='utf-8')))
S = ['X_E7', 'W_T47', 'V_E10', 'U_E12', 'Q_E13']
NAME = dict(zip(S, ['S1', 'S2', 'S3', 'S4', 'S5']))


def lchoose(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def hyp(k, K, n, N):  # P(X=k): N total, K successes (SPEC), n drawn (deliberate)
    if k < max(0, n + K - N) or k > min(n, K):
        return 0.0
    return math.exp(lchoose(K, k) + lchoose(N - K, n - k) - lchoose(N, n))


def fisher(dS, dN, aS, aN):
    N = dN + aN; K = dS + aS; n = dN
    lo, hi = max(0, n + K - N), min(n, K)
    p1 = sum(hyp(k, K, n, N) for k in range(dS, hi + 1))
    p0 = hyp(dS, K, n, N)
    p2 = sum(hyp(k, K, n, N) for k in range(lo, hi + 1) if hyp(k, K, n, N) <= p0 * (1 + 1e-7))
    return p1, min(1.0, p2)


def hw(dS, dN, aS, aN):
    a, b, c, d = dS + .5, dN - dS + .5, aS + .5, aN - aS + .5
    y = math.log(a * d / (b * c)); s = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return math.exp(y), math.exp(y - 1.96 * s), math.exp(y + 1.96 * s)


def wilson(x, n, z=1.96):
    p = x / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return round(c - h, 3), round(c + h, 3)


def tab(rows, k='gpt_kind'):
    return (sum(r[k] == 'DELIBERATE' and r['direction'] == 'SPEC' for r in rows), sum(r[k] == 'DELIBERATE' and r['direction'] in ('SPEC', 'IMPL') for r in rows),
            sum(r[k] == 'ACCIDENTAL' and r['direction'] == 'SPEC' for r in rows), sum(r[k] == 'ACCIDENTAL' and r['direction'] in ('SPEC', 'IMPL') for r in rows))


def kappa(pairs):
    n = len(pairs); po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs); cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def macro_f1(pred, truth):
    f = []
    for c in ('SPEC', 'IMPL'):
        tp = sum(p == c and t == c for p, t in zip(pred, truth)); fp = sum(p == c and t != c for p, t in zip(pred, truth)); fn = sum(p != c and t == c for p, t in zip(pred, truth))
        f.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return sum(f) / 2


print('== Table 1')
for s in S + ['ALL']:
    R = [r for r in D if s == 'ALL' or r['sample'] == s]
    print(NAME.get(s, s), len(R), dict(collections.Counter(r['direction'] for r in R)), 'clusters', len({r['cluster'] for r in R}), 'repos', len({r['repo'] for r in R}),
          'gpt', dict(collections.Counter(r['gpt_kind'] for r in R)), 'claude', dict(collections.Counter(r['claude_kind'] for r in R)))
print('== repo overlap across samples')
rs = {s: {r['repo'] for r in D if r['sample'] == s} for s in S}
multi = collections.Counter(rp for s in S for rp in rs[s])
print('repos in >1 sample:', {rp: [NAME[s] for s in S if rp in rs[s]] for rp, c in multi.items() if c > 1})
print('S5 repos also in S1-S4:', rs['Q_E13'] & set().union(*[rs[s] for s in S[:4]]))
print('max items per repo per sample:', {NAME[s]: max(collections.Counter(r['repo'] for r in D if r['sample'] == s).values()) for s in S})
print('items per repo pooled:', sorted(collections.Counter(r['repo'] for r in D).values()))
print('== Table 3 / per-sample tests, GPT and Claude kinds')
for k in ('gpt_kind', 'claude_kind'):
    ts = []
    for s in S:
        t = tab([r for r in D if r['sample'] == s], k); ts.append(t)
        p1, p2 = fisher(*t); o = hw(*t)
        print(k, NAME[s], t, 'OR %.1f [%.1f, %.1f]' % o, 'p1 %.2g p2 %.2g' % (p1, p2))
    tot = [sum(x) for x in zip(*ts)]
    print(k, 'pooled', tot, 'RD %.3f' % (tot[0] / tot[1] - tot[2] / tot[3]))
    # DL random effects
    ys = []
    for t in ts:
        dS, dN, aS, aN = t; a, b, c, d = dS + .5, dN - dS + .5, aS + .5, aN - aS + .5
        ys.append((math.log(a * d / (b * c)), 1 / a + 1 / b + 1 / c + 1 / d))
    w = [1 / v for _, v in ys]; yf = sum(wi * y for wi, (y, _) in zip(w, ys)) / sum(w)
    Q = sum(wi * (y - yf) ** 2 for wi, (y, _) in zip(w, ys)); C = sum(w) - sum(x * x for x in w) / sum(w); tau2 = max(0, (Q - 4) / C)
    wr = [1 / (v + tau2) for _, v in ys]; yr = sum(wi * y for wi, (y, _) in zip(wr, ys)) / sum(wr); se = math.sqrt(1 / sum(wr))
    num = sum(dS * (aN - aS) / (dN + aN) for dS, dN, aS, aN in ts); den = sum((dN - dS) * aS / (dN + aN) for dS, dN, aS, aN in ts)
    print(k, 'RE OR %.1f [%.1f, %.1f] tau2 %.3f Q %.2f I2 %.0f%% ; MH %.1f' % (math.exp(yr), math.exp(yr - 1.96 * se), math.exp(yr + 1.96 * se), tau2, Q, max(0, (Q - 4) / Q) * 100, num / den if den else float('inf')))
print('== two-sided p for cited kind tests (one-sided, two-sided)')
for lab, t in [('S3 cluster', (7, 11, 1, 9)), ('S4 cluster', (11, 11, 2, 13)), ('S5 cluster', (22, 29, 1, 13)), ('E8 S1 SAME', (22, 29, 0, 6)),
               ('E8 pooled', (39, 48, 0, 10)), ('E14 SAME', (37, 48, 3, 26)), ('E14 S5', (24, 30, 0, 10)), ('E14 DIFFERENT', (22, 44, 6, 9)),
               ('E14 all', (62, 95, 9, 35)), ('S4 Claude', (17, 17, 1, 17)), ('S5 Claude', (34, 40, 0, 18)), ('S5 Claude cl', (23, 28, 0, 12)),
               ('E11', (67, 81, 1, 39)), ('E11 cl', (38, 51, 1, 30)), ('S1 conf3', (12, 16, 0, 5)), ('S1 <500', (12, 16, 0, 6)), ('S1 >=500', (14, 17, 0, 5)),
               ('S1 nocross', (19, 24, 0, 10)), ('E8 nonNONE', (47, 68, 1, 12)), ('spec S1', (15, 18, 11, 26)), ('spec S3-5', (37, 43, 36, 79)), ('spec within D', (37, 40, 30, 39)),
               ('P1 spec', (5, 6, 21, 38)), ('E8 lic', (37, 46, 0, 10)), ('miss S2', (5, 11, 8, 26)), ('miss S2 desc', (9, 15, 8, 26))]:
    p1, p2 = fisher(*t); print(lab, t, 'p1 %.3g p2 %.3g' % (p1, p2), 'OR %.1f [%.1f, %.1f]' % hw(*t))
print('== Wilson')
for x, n in [(44, 50), (33, 43), (39, 48), (0, 10), (68, 74), (118, 145), (26, 33), (0, 11), (0, 6), (22, 29)]:
    print(x, n, round(x / n, 3), wilson(x, n))
print('== counter-examples')
for lab, kk, dd in [('ACC->SPEC', 'ACCIDENTAL', 'SPEC'), ('DEL->IMPL', 'DELIBERATE', 'IMPL')]:
    R = [r for r in D if r['gpt_kind'] == kk and r['direction'] == dd]
    print(lab, len(R), 'clusters', len({r['cluster'] for r in R}), 'samples', sorted({NAME[r['sample']] for r in R}), dict(collections.Counter(r['contract_kind'] for r in R)))
print('== contract style')
CF = {'annotations', 'jvm_annotation', 'jvm_annotations'}
for lab, sel in [('code-first', lambda r: r['contract_kind'] in CF), ('design-first', lambda r: r['contract_kind'] not in CF)]:
    R = [r for r in D if sel(r)]
    print(lab, len(R), tab(R), 'accid among decided', sum(r['gpt_kind'] == 'ACCIDENTAL' for r in R), 'of', len(R), dict(collections.Counter(r['contract_kind'] for r in R)))
print('== BOTH item', [(r['item_id'], r['gpt_kind'], r['claude_kind']) for r in D if r['direction'] == 'BOTH'])
print('== inter-model agreement on both-decided items (GPT vs Claude)')
for lab, ss in [('S1-S3', S[:3]), ('S4', S[3:4]), ('S5', S[4:])]:
    R = [r for r in D if r['sample'] in ss and r['direction'] in ('SPEC', 'IMPL') and r['gpt_kind'] != 'UNCLEAR' and r['claude_kind'] != 'UNCLEAR']
    pr = [(r['gpt_kind'], r['claude_kind']) for r in R]
    print(lab, sum(a == b for a, b in pr), '/', len(pr), 'kappa %.3f' % kappa(pr))
print('== kind-rule macro-F1')
def rule(R, k='gpt_kind'):
    pred = [{'DELIBERATE': 'SPEC', 'ACCIDENTAL': 'IMPL'}.get(r[k], 'ABSTAIN') for r in R]
    return macro_f1(pred, [r['direction'] for r in R]), sum(p != 'ABSTAIN' for p in pred) / len(R)
for lab, ss in [('S1', ['X_E7']), ('S1+S2', ['X_E7', 'W_T47']), ('S3', ['V_E10']), ('S4', ['U_E12']), ('S5', ['Q_E13']), ('S3-S5', S[2:]), ('all', S)]:
    R = [r for r in D if r['sample'] in ss and r['direction'] in ('SPEC', 'IMPL')]
    print(lab, len(R), 'GPT F1 %.3f cov %.2f' % rule(R), 'Claude F1 %.3f cov %.2f' % rule(R, 'claude_kind'))
R = [r for r in D if r['direction'] in ('SPEC', 'IMPL') and r['gpt_kind'] in ('DELIBERATE', 'ACCIDENTAL')]
print('decided GPT n', len(R), 'rule F1 %.3f' % macro_f1([{'DELIBERATE': 'SPEC', 'ACCIDENTAL': 'IMPL'}[r['gpt_kind']] for r in R], [r['direction'] for r in R]))
print('== worst case UNCLEAR')
for k in ('gpt_kind', 'claude_kind'):
    R = [r for r in D if r['direction'] in ('SPEC', 'IMPL')]
    dS, dN, aS, aN = tab(R, k)
    u = [r for r in R if r[k] == 'UNCLEAR']
    uS = sum(r['direction'] == 'SPEC' for r in u); uI = len(u) - uS
    print(k, f'{dS}/{dN + uI} vs {aS + uS}/{aN + uS}', 'RD %.3f' % (dS / (dN + uI) - (aS + uS) / (aN + uS)), 'UNCLEAR', len(u))
print('== confidence')
for d in ('SPEC', 'IMPL'):
    print(d, collections.Counter(r['confidence'] for r in D if r['direction'] == d))
print('== cluster sizes', sorted(collections.Counter(collections.Counter(r['cluster'] for r in D).values()).items()))
print('== direction totals SPEC share of single-sided', sum(r['direction'] == 'SPEC' for r in D), sum(r['direction'] in ('SPEC', 'IMPL') for r in D))
