"""OM_DEVIATIONS D5 addendum (written after the single score_om.py run, 2026-12-05).
The frozen score_om.py skips H-OM-2 when H-OM-1 is INSUFFICIENT (a `continue` placed before the H-OM-2 block),
although OM_PLAN.md defines H-OM-2 independently. This script imports the frozen module unchanged and runs the
H-OM-2 block verbatim (same final-kind rule, same kappa function, same 'both decided' filter, same 0.60 threshold).
/usr/bin/python3 -I -B score_om_h2_addendum.py --pair O1 O2 --pair O3 O4 > om_score_h2_addendum_output.txt"""
import argparse, collections, csv, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score_om as S

ap = argparse.ArgumentParser(); ap.add_argument('--pair', nargs=2, action='append', required=True); a = ap.parse_args()
items = {r['item_id']: r for r in csv.DictReader(open(S.H.parent / 'analysis/items.csv', encoding='utf-8')) if r['direction'] in ('SPEC', 'IMPL')}
ids = sorted(items)
for c1, c2 in a.pair:
    A = {r['item_id']: r for r in csv.DictReader(open(S.H / f'outputs/codes_{c1}.csv', encoding='utf-8'))}
    B = {r['item_id']: r for r in csv.DictReader(open(S.H / f'outputs/codes_{c2}.csv', encoding='utf-8'))}
    k = lambda d, i: d[i]['divergence_kind'].strip().upper()
    fin = {i: k(A, i) if k(A, i) == k(B, i) and k(A, i) in S.KINDS else 'UNCLEAR' for i in ids}
    print(f'== pair {c1}/{c2}')
    for fam in ('gpt_kind', 'claude_kind'):
        both = [i for i in ids if fin[i] in S.KINDS and items[i][fam] in S.KINDS]
        kk = S.kappa([fin[i] for i in both], [items[i][fam] for i in both])
        print(f'   H-OM-2 vs {fam}: {sum(fin[i]==items[i][fam] for i in both)}/{len(both)} agree, kappa {kk:.3f}'
              + (f' -> {"PASS" if kk >= 0.6 else "FAIL"}' if fam == 'gpt_kind' else ''))
        # descriptive (not in plan): marginal composition of the both-decided set
        print(f'      [descriptive] open {dict(collections.Counter(fin[i] for i in both))}; {fam} {dict(collections.Counter(items[i][fam] for i in both))}')
