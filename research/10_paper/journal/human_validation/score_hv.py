"""HV scorer (frozen before the kit is handed out). Run once after the annotation outputs are frozen:
/usr/bin/python3 -I -B score_hv.py [--root DIR] > hv_score_output.txt
Inputs (relative to root = this folder): key/hv_key.csv; kit/annotator_A.csv, kit/annotator_B.csv, kit/adjudication.csv;
../analysis/items.csv (direction and GPT/Claude final kinds per original item). Implements HV_PLAN.md."""
import argparse, collections, csv, math, random, sys
from pathlib import Path

KINDS = ('DELIBERATE', 'ACCIDENTAL', 'UNCLEAR'); SPECS = ('SPECIFIC', 'GENERIC', 'UNCLEAR'); MIN_ARM = 10


def rd(p):
    return {r['item_id'] if 'item_id' in r else r['hv_id']: r for r in csv.DictReader(open(p, encoding='utf-8-sig'))}


def kappa(xs, ys):
    n = len(xs)
    if not n: return float('nan')
    po = sum(x == y for x, y in zip(xs, ys)) / n; cats = set(xs) | set(ys)
    pe = sum(xs.count(c) / n * ys.count(c) / n for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def fisher_one_sided(dS, dN, aS, aN):
    """P(X >= dS) under the hypergeometric with margins (exact)."""
    N, K, n = dN + aN, dS + aS, dN
    tot = math.comb(N, n); return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(dS, min(K, n) + 1)) / tot


def norm(v, allowed):
    v = (v or '').strip().upper(); return v if v in allowed else 'UNCLEAR'


def score(root):
    root = Path(root)
    key = {r['hv_id']: r for r in csv.DictReader(open(root / 'key/hv_key.csv', encoding='utf-8'))}
    A, B = rd(root / 'kit/annotator_A.csv'), rd(root / 'kit/annotator_B.csv'); adj = rd(root / 'kit/adjudication.csv')
    items = {(r['sample'], r['item_id']): r for r in csv.DictReader(open(root.parent / 'analysis/items.csv', encoding='utf-8'))}
    ids = sorted(key)
    for nm, s in (('A', A), ('B', B)):
        miss = [i for i in ids if not (s.get(i, {}).get('divergence_kind') or '').strip()]
        if miss: raise ValueError(f'annotator {nm} has {len(miss)} empty rows, e.g. {miss[:3]}')
    a = {i: norm(A[i]['divergence_kind'], KINDS) for i in ids}; b = {i: norm(B[i]['divergence_kind'], KINDS) for i in ids}
    cons = {}
    for i in ids:
        if a[i] == b[i]: cons[i] = a[i]
        elif i in adj and (adj[i].get('divergence_kind') or '').strip(): cons[i] = norm(adj[i]['divergence_kind'], KINDS)
        else: raise ValueError(f'disagreement without adjudication: {i}')
    orig = {i: items[(key[i]['sample'], key[i]['item_id'])] for i in ids}
    T = {i: orig[i]['direction'] for i in ids}; repo = {i: key[i]['repo'] for i in ids}
    print(f'== HV: n={len(ids)}; repos {len(set(repo.values()))}; samples {dict(collections.Counter(key[i]["sample"] for i in ids))}')
    k1 = kappa([a[i] for i in ids], [b[i] for i in ids])
    rng = random.Random(1); repos = sorted(set(repo.values())); byr = collections.defaultdict(list)
    for i in ids: byr[repo[i]].append(i)
    ks = sorted(kappa([a[i] for i in s], [b[i] for i in s]) for s in ([x for r in (rng.choice(repos) for _ in repos) for x in byr[r]] for _ in range(2000)))
    print(f'   H-HV-1 A vs B kappa(divergence_kind) {k1:.3f} cluster-boot 95% [{ks[50]:.3f}, {ks[1949]:.3f}]; raw agreement '
          f'{sum(a[i]==b[i] for i in ids)}/{len(ids)} -> {"PASS" if k1 >= 0.6 else "FAIL"}')
    sa = {i: norm(A[i].get('contract_specificity'), SPECS) for i in ids}; sb = {i: norm(B[i].get('contract_specificity'), SPECS) for i in ids}
    print(f'   A vs B kappa(contract_specificity) {kappa([sa[i] for i in ids], [sb[i] for i in ids]):.3f}')
    print(f'   consensus kinds: {dict(collections.Counter(cons.values()))}; adjudicated {sum(a[i]!=b[i] for i in ids)}')
    dS = sum(cons[i] == 'DELIBERATE' and T[i] == 'SPEC' for i in ids); dN = sum(cons[i] == 'DELIBERATE' for i in ids)
    aS = sum(cons[i] == 'ACCIDENTAL' and T[i] == 'SPEC' for i in ids); aN = sum(cons[i] == 'ACCIDENTAL' for i in ids)
    if min(dN, aN) < MIN_ARM:
        print(f'   H-HV-2 {dS}/{dN} vs {aS}/{aN} -> INSUFFICIENT (arm < {MIN_ARM})')
    else:
        p = fisher_one_sided(dS, dN, aS, aN); rds = []
        for _ in range(2000):
            s = [x for r in (rng.choice(repos) for _ in repos) for x in byr[r]]
            d = [i for i in s if cons[i] == 'DELIBERATE']; c = [i for i in s if cons[i] == 'ACCIDENTAL']
            if d and c: rds.append(sum(T[i] == 'SPEC' for i in d) / len(d) - sum(T[i] == 'SPEC' for i in c) / len(c))
        rds.sort(); lo, hi = rds[int(.025 * len(rds))], rds[int(.975 * len(rds)) - 1]
        v = 'PASS' if p < .05 and lo > 0 else 'FAIL'
        print(f'   H-HV-2 human consensus: DELIBERATE->SPEC {dS}/{dN} vs ACCIDENTAL->SPEC {aS}/{aN}; Fisher one-sided p={p:.3g}; '
              f'RD {dS/dN-aS/aN:.3f} cluster-boot 95% [{lo:.3f}, {hi:.3f}] -> {v}')
    for fam in ('gpt_kind', 'claude_kind'):
        both = [i for i in ids if cons[i] in KINDS[:2] and orig[i][fam] in KINDS[:2]]
        kk = kappa([cons[i] for i in both], [orig[i][fam] for i in both]) if both else float('nan')
        tag = 'H-HV-3' if fam == 'gpt_kind' else 'H-HV-3 (Claude check)'
        print(f'   {tag} human consensus vs {fam} on {len(both)} both-decided: agree {sum(cons[i]==orig[i][fam] for i in both)}, kappa {kk:.3f}'
              + (f' -> {"PASS" if kk >= 0.6 else "FAIL"}' if fam == 'gpt_kind' else ''))
        print(f'      confusion (human, llm): {dict(sorted(collections.Counter((cons[i], orig[i][fam]) for i in ids).items()))}')
    for nm, k, n in (('ACCIDENTAL->IMPL', aN - aS, aN), ('DELIBERATE->SPEC', dS, dN)):
        print(f'   precision {nm} (human kinds): {k}/{n}')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root', default=str(Path(__file__).resolve().parent)); score(ap.parse_args().root)


if __name__ == '__main__':
    main()
