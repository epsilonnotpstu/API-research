"""E14 scorer (frozen before any E14 run). Run from 08_experiments: /usr/bin/python3 -I -B E14_blindall/score_e14.py [--root R] [--out F]
Inputs: E7_mining/key/e10_key.csv, e12_key.csv, e13_key.csv (truth, repo); E2_labelling/e14_write_b*/props_W3.csv;
E2_labelling/e14_match/match_J3.csv, match_J4.csv; E2_labelling/e14_code_b*/codes_K7.csv, codes_K8.csv;
original GPT final kinds from e10_blind (C9/C10), e12_blind (C11/C12), e13_blind (C13/C14). Implements E14_PLAN.md."""
import argparse, collections, csv, math, random, re, sys
from pathlib import Path
csv.field_size_limit(sys.maxsize)

KINDS = ('DELIBERATE', 'ACCIDENTAL'); DEC = ('SPEC', 'IMPL'); MIN_ARM = 8
CUE = re.compile(r"\b(omit\w*|never|missing|lack\w*|ignor\w*|forg[eo]t\w*|fail\w*|without|unhandled|does not (?:handle|check|set|map|validate|read)|"
                 r"no (?:mapping|handler|check|validation)|null|exception|crash\w*|oversight|cause[sd]?|because|since|deliberate\w*|accidental\w*|"
                 r"intentional\w*|forgot|bug|wrong|correct|incorrect|should|mistake)\b", re.I)
SETS = (('e10_key.csv', 'e10_blind', ('C9', 'C10')), ('e12_key.csv', 'e12_blind', ('C11', 'C12')), ('e13_key.csv', 'e13_blind', ('C13', 'C14')))


def rd(p):
    return {r['item_id'].strip(): r for r in csv.DictReader(open(p, newline='', encoding='utf-8-sig'))}


def merged(E, pattern, name):
    d = {}
    for b in sorted(E.glob(pattern)):
        if (b / name).exists(): d.update(rd(b / name))
    return d


def kind(d, i):
    return (d.get(i, {}).get('divergence_kind') or '').strip().upper()


def fin(a, b, i):
    x, y = kind(a, i), kind(b, i)
    return x if x == y and x in KINDS + ('UNCLEAR',) else 'UNCLEAR'


def kappa(xs, ys):
    n = len(xs)
    if not n: return float('nan')
    po = sum(x == y for x, y in zip(xs, ys)) / n; pe = sum(xs.count(c) / n * ys.count(c) / n for c in set(xs) | set(ys))
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def fisher_one_sided(dS, dN, aS, aN):
    N, K, n = dN + aN, dS + aS, dN
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(dS, min(K, n) + 1)) / math.comb(N, n)


def analyse(tag, ids, kd, T, repo, res, primary=False):
    dS = sum(kd[i] == 'DELIBERATE' and T[i] == 'SPEC' for i in ids); dN = sum(kd[i] == 'DELIBERATE' for i in ids)
    aS = sum(kd[i] == 'ACCIDENTAL' and T[i] == 'SPEC' for i in ids); aN = sum(kd[i] == 'ACCIDENTAL' for i in ids)
    if min(dN, aN) < MIN_ARM:
        v = f'INSUFFICIENT (arm < {MIN_ARM})'; p = float('nan'); lo = hi = float('nan')
    else:
        p = fisher_one_sided(dS, dN, aS, aN); rng = random.Random(1); byr = collections.defaultdict(list)
        for i in ids: byr[repo[i]].append(i)
        keys = sorted(byr); rds = []
        for _ in range(2000):
            s = [x for k in (rng.choice(keys) for _ in keys) for x in byr[k]]
            d = [i for i in s if kd[i] == 'DELIBERATE']; c = [i for i in s if kd[i] == 'ACCIDENTAL']
            if d and c: rds.append(sum(T[i] == 'SPEC' for i in d) / len(d) - sum(T[i] == 'SPEC' for i in c) / len(c))
        rds.sort(); lo, hi = rds[int(.025 * len(rds))], rds[int(.975 * len(rds)) - 1]
        v = 'PASS' if p < .05 and lo > 0 else 'FAIL'
    txt = f'{dS}/{dN} vs {aS}/{aN}; Fisher one-sided p={p:.3g}; cluster-boot RD 95% [{lo:.3f}, {hi:.3f}] -> {v}'
    print(f'   {tag}: {txt}'); res.append((tag, txt))


def score(root, out=None):
    root = Path(root); K = root / 'E7_mining/key'; E = root / 'E2_labelling'
    T, repo, sample, gpt, miner = {}, {}, {}, {}, {}
    for kf, pkg, (c1, c2) in SETS:
        key = rd(K / kf); A, B = rd(E / pkg / f'codes_{c1}.csv'), rd(E / pkg / f'codes_{c2}.csv'); props = rd(E / pkg / 'items.csv')
        for i, r in key.items():
            if r.get('set', 'new') != 'new': continue
            T[i] = r['truth_direction'].strip().upper(); repo[i] = f'{kf}:{r["repo"]}'; sample[i] = kf.split('_')[0]
            gpt[i] = fin(A, B, i); miner[i] = props[i]['proposition']
    W = merged(E, 'e14_write_b*', 'props_W3.csv'); J3, J4 = rd(E / 'e14_match/match_J3.csv'), rd(E / 'e14_match/match_J4.csv')
    K7, K8 = merged(E, 'e14_code_b*', 'codes_K7.csv'), merged(E, 'e14_code_b*', 'codes_K8.csv')
    allids = sorted(T); miss = [i for i in allids if i not in W]
    if miss: raise ValueError(f'writer missing {len(miss)} items, e.g. {miss[:3]}')
    none = {i for i in allids if W[i]['proposition'].strip().upper() in ('NONE', '')}
    ids = [i for i in allids if T[i] in DEC]
    m3 = {i: (J3.get(i, {}).get('match') or 'NONE').strip().upper() for i in allids}; m4 = {i: (J4.get(i, {}).get('match') or 'NONE').strip().upper() for i in allids}
    kd = {i: fin(K7, K8, i) for i in allids}
    res = []
    print(f'== E14: items {len(allids)} (SPEC/IMPL {len(ids)}); writer NONE {len(none)}; samples {dict(collections.Counter(sample[i] for i in allids))}')
    print(f'   J3 match: {dict(collections.Counter(m3.values()))}; J4: {dict(collections.Counter(m4.values()))}; J3-J4 kappa {kappa([m3[i] for i in allids], [m4[i] for i in allids]):.3f}')
    coded = [i for i in allids if i not in none]
    print(f'   K7-K8 kappa {kappa([kind(K7, i) or "MISSING" for i in coded], [kind(K8, i) or "MISSING" for i in coded]):.3f}; final kinds {dict(collections.Counter(kd[i] for i in coded))}')
    nn = [i for i in allids if i not in none]; cue = {i for i in nn if CUE.search(W[i]['proposition'])}
    share = len(cue) / len(nn) if nn else float('nan')
    print(f'   H-E14-2 banned-cue propositions: {len(cue)}/{len(nn)} = {share:.3f} -> {"PASS" if share <= .10 else "FAIL (cue-free sensitivity below)"}')
    res.append(('H-E14-2', f'{len(cue)}/{len(nn)}'))
    same = [i for i in ids if m3[i] == 'SAME' and i not in none]
    analyse('H-E14-1 (J3=SAME)', same, kd, T, repo, res, True)
    analyse('sens (a) J3 in SAME/PARTIAL', [i for i in ids if m3[i] in ('SAME', 'PARTIAL') and i not in none], kd, T, repo, res)
    analyse('sens (b) J3=J4=SAME', [i for i in ids if m3[i] == 'SAME' and m4[i] == 'SAME' and i not in none], kd, T, repo, res)
    analyse('sens (c) J3=SAME, cue-free props', [i for i in same if i not in cue], kd, T, repo, res)
    for s in sorted(set(sample.values())):
        analyse(f'   per-sample {s} (J3=SAME)', [i for i in same if sample[i] == s], kd, T, repo, res)
    both = [i for i in same if kd[i] in KINDS and gpt[i] in KINDS]
    print(f'   E14 final vs original GPT final kinds on SAME: {sum(kd[i]==gpt[i] for i in both)}/{len(both)}, kappa {kappa([kd[i] for i in both], [gpt[i] for i in both]):.3f}')
    print(f'   original-proposition cue share among SAME: {sum(bool(CUE.search(miner[i])) for i in same)}/{len(same)}')
    if out:
        with open(out, 'w', newline='') as fh:
            w = csv.writer(fh, lineterminator='\n'); w.writerow(['measure', 'result']); w.writerows(res)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root', default=str(Path(__file__).resolve().parent.parent)); ap.add_argument('--out')
    a = ap.parse_args(); score(a.root, a.out)


if __name__ == '__main__':
    main()
