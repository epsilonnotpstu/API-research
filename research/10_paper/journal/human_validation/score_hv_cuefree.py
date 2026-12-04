"""HV amendment 1, A1: descriptive scorer for the cue-free arm (no PASS/FAIL). Run once, after the cue-free sheets are frozen.
Inputs: kit/annotator_A_cuefree.csv, kit/annotator_B_cuefree.csv, kit/adjudication_cuefree.csv, key/hv_cuefree_key.csv,
analysis/items.csv (direction), blind LLM kinds: e8_code C3/C4 (X), e8b_code C5/C6 (W), e14_code_b* K7/K8 (V/U/Q).
Run: /usr/bin/python3 -I -B score_hv_cuefree.py"""
import csv, sys
from pathlib import Path
H = Path(__file__).resolve().parent; E = H.parents[2] / '08_experiments/E2_labelling'
KINDS = ('DELIBERATE', 'ACCIDENTAL')


def rd(p):
    return {r['item_id'].strip(): r for r in csv.DictReader(open(p, newline='', encoding='utf-8-sig'))}


def kind(d, i):
    return (d.get(i, {}).get('divergence_kind') or '').strip().upper()


def kappa(xs, ys):
    n = len(xs)
    if not n: return float('nan')
    po = sum(x == y for x, y in zip(xs, ys)) / n; pe = sum(xs.count(c) / n * ys.count(c) / n for c in set(xs) | set(ys))
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def llm_kinds():
    out = {}
    for a, b in ((E / 'e8_code/codes_C3.csv', E / 'e8_code/codes_C4.csv'), (E / 'e8b_code/codes_C5.csv', E / 'e8b_code/codes_C6.csv')):
        A, B = rd(a), rd(b)
        for i in A: out[i] = kind(A, i) if kind(A, i) == kind(B, i) else 'UNCLEAR'
    A, B = {}, {}
    for d in sorted(E.glob('e14_code_b*')):
        A.update(rd(d / 'codes_K7.csv')); B.update(rd(d / 'codes_K8.csv'))
    for i in A: out[i] = kind(A, i) if kind(A, i) == kind(B, i) else 'UNCLEAR'
    return out


def main(kit=H / 'kit'):
    A, B, J = rd(kit / 'annotator_A_cuefree.csv'), rd(kit / 'annotator_B_cuefree.csv'), rd(kit / 'adjudication_cuefree.csv')
    key = rd_key(H / 'key/hv_cuefree_key.csv'); T = {r['item_id']: r['direction'] for r in csv.DictReader(open(H.parent / 'analysis/items.csv', encoding='utf-8'))}
    ids = sorted(key)
    if any(kind(A, i) == '' or kind(B, i) == '' for i in ids): sys.exit('incomplete sheets')
    print('HV cue-free arm (descriptive; amendment 1, A1). items', len(ids))
    print(f'  A-B kappa (divergence_kind): {kappa([kind(A, i) for i in ids], [kind(B, i) for i in ids]):.3f}; raw agreement {sum(kind(A, i) == kind(B, i) for i in ids)}/{len(ids)}')
    cons = {i: kind(A, i) if kind(A, i) == kind(B, i) else (kind(J, i) or 'UNCLEAR') for i in ids}
    for lab, kd in (('consensus', cons), ('annotator A', {i: kind(A, i) for i in ids}), ('annotator B', {i: kind(B, i) for i in ids})):
        t = {(k, d): sum(kd[i] == k and T[key[i]['item_id']] == d for i in ids) for k in KINDS for d in ('SPEC', 'IMPL')}
        print(f'  {lab}: DELIBERATE SPEC/IMPL {t["DELIBERATE", "SPEC"]}/{t["DELIBERATE", "IMPL"]}; ACCIDENTAL SPEC/IMPL {t["ACCIDENTAL", "SPEC"]}/{t["ACCIDENTAL", "IMPL"]}; '
              f'UNCLEAR {sum(kd[i] not in KINDS for i in ids)}')
    L = llm_kinds(); both = [i for i in ids if cons[i] in KINDS and L.get(key[i]['item_id']) in KINDS]
    print(f'  consensus vs blind LLM kinds: {sum(cons[i] == L[key[i]["item_id"]] for i in both)}/{len(both)}, kappa {kappa([cons[i] for i in both], [L[key[i]["item_id"]] for i in both]):.3f}')


def rd_key(p):
    return {r['hv_id']: r for r in csv.DictReader(open(p, newline='', encoding='utf-8'))}


if __name__ == '__main__':
    main()
