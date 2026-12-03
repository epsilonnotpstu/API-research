"""OM scorer (frozen before any open-model run; OM_PLAN.md). Run after outputs are frozen:
/usr/bin/python3 -I -B score_om.py --pair O1 O2 [--pair O3 O4 ...] > om_score_output.txt
For each pair (two runs: two open models, or one model with prompt variants a/b): final kind = agreement else UNCLEAR.
Reports per pair: within-pair kappa, parse failures, kind x direction (Fisher one-sided + repository-cluster bootstrap RD CI),
agreement with GPT and Claude final kinds (kappa on both-decided items). Verdicts per OM_PLAN.md."""
import argparse, collections, csv, math, random
from pathlib import Path

H = Path(__file__).resolve().parent; KINDS = ('DELIBERATE', 'ACCIDENTAL')


def kappa(xs, ys):
    n = len(xs)
    if not n: return float('nan')
    po = sum(x == y for x, y in zip(xs, ys)) / n; pe = sum(xs.count(c) / n * ys.count(c) / n for c in set(xs) | set(ys))
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def fisher_one_sided(dS, dN, aS, aN):
    N, K, n = dN + aN, dS + aS, dN
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(dS, min(K, n) + 1)) / math.comb(N, n)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--pair', nargs=2, action='append', required=True); a = ap.parse_args()
    items = {r['item_id']: r for r in csv.DictReader(open(H.parent / 'analysis/items.csv', encoding='utf-8')) if r['direction'] in ('SPEC', 'IMPL')}
    ids = sorted(items)
    for c1, c2 in a.pair:
        A = {r['item_id']: r for r in csv.DictReader(open(H / f'outputs/codes_{c1}.csv', encoding='utf-8'))}
        B = {r['item_id']: r for r in csv.DictReader(open(H / f'outputs/codes_{c2}.csv', encoding='utf-8'))}
        miss = [i for i in ids if i not in A or i not in B]
        if miss: raise SystemExit(f'pair {c1}/{c2} incomplete: {len(miss)} items missing')
        k = lambda d, i: d[i]['divergence_kind'].strip().upper()
        fin = {i: k(A, i) if k(A, i) == k(B, i) and k(A, i) in KINDS else 'UNCLEAR' for i in ids}
        pf = sum(A[i]['parse_ok'] != 'True' for i in ids) + sum(B[i]['parse_ok'] != 'True' for i in ids)
        print(f'== pair {c1}/{c2} ({A[ids[0]]["model"]} | {B[ids[0]]["model"]}): within-pair kappa {kappa([k(A,i) for i in ids],[k(B,i) for i in ids]):.3f}; '
              f'parse failures {pf}; final {dict(collections.Counter(fin.values()))}')
        T = {i: items[i]['direction'] for i in ids}
        dS = sum(fin[i] == 'DELIBERATE' and T[i] == 'SPEC' for i in ids); dN = sum(fin[i] == 'DELIBERATE' for i in ids)
        aS = sum(fin[i] == 'ACCIDENTAL' and T[i] == 'SPEC' for i in ids); aN = sum(fin[i] == 'ACCIDENTAL' for i in ids)
        if min(dN, aN) < 10: print(f'   H-OM-1 {dS}/{dN} vs {aS}/{aN} -> INSUFFICIENT'); continue
        p = fisher_one_sided(dS, dN, aS, aN); rng = random.Random(1); byr = collections.defaultdict(list)
        for i in ids: byr[(items[i]['sample'], items[i]['repo'])].append(i)
        keys = sorted(byr); rds = []
        for _ in range(2000):
            s = [x for kk in (rng.choice(keys) for _ in keys) for x in byr[kk]]
            d = [i for i in s if fin[i] == 'DELIBERATE']; c = [i for i in s if fin[i] == 'ACCIDENTAL']
            if d and c: rds.append(sum(T[i] == 'SPEC' for i in d) / len(d) - sum(T[i] == 'SPEC' for i in c) / len(c))
        rds.sort(); lo, hi = rds[int(.025 * len(rds))], rds[int(.975 * len(rds)) - 1]
        print(f'   H-OM-1 kind x direction: {dS}/{dN} vs {aS}/{aN}; p={p:.3g}; RD {dS/dN-aS/aN:.3f} [{lo:.3f}, {hi:.3f}] -> {"PASS" if p < .05 and lo > 0 else "FAIL"}')
        for fam in ('gpt_kind', 'claude_kind'):
            both = [i for i in ids if fin[i] in KINDS and items[i][fam] in KINDS]
            kk = kappa([fin[i] for i in both], [items[i][fam] for i in both])
            print(f'   H-OM-2 vs {fam}: {sum(fin[i]==items[i][fam] for i in both)}/{len(both)} agree, kappa {kk:.3f}'
                  + (f' -> {"PASS" if kk >= 0.6 else "FAIL"}' if fam == 'gpt_kind' else ''))


if __name__ == '__main__':
    main()
