"""POST HOC (not pre-registered; written 2026-12-05 after the single score_om.py run).
Descriptive: how the 45,000-character context budget truncated each item (using the frozen run_kind_coder.files_text),
and the open-model final kinds split by whether any implementation text was visible.
/usr/bin/python3 -B om_truncation_posthoc.py > om_truncation_posthoc_output.txt"""
import collections, csv, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); sys.argv = sys.argv[:1]
import run_kind_coder as R
BUDGET = 45000
items = [r for r in csv.DictReader(open(R.H.parent / 'analysis/items.csv', encoding='utf-8')) if r['direction'] in ('SPEC', 'IMPL')]
vis = {}
for it in items:
    full = R.files_text(R.E / R.PKG[it['sample']] / it['item_id'], 10 ** 12)
    contract_len = len(full.split('\n=== impl/')[0])
    vis[it['item_id']] = 'no_impl_visible' if contract_len >= BUDGET else ('truncated_impl_partly_visible' if len(full) > BUDGET else 'complete')
print('context status (n=%d):' % len(items), dict(collections.Counter(vis.values())))
for c1, c2 in (('O1', 'O2'), ('O3', 'O4')):
    A = {r['item_id']: r['divergence_kind'] for r in csv.DictReader(open(H / f'outputs/codes_{c1}.csv', encoding='utf-8'))}
    B = {r['item_id']: r['divergence_kind'] for r in csv.DictReader(open(H / f'outputs/codes_{c2}.csv', encoding='utf-8'))}
    fin = {i: A[i] if A[i] == B[i] and A[i] in R.__dict__.get('KINDS', ('DELIBERATE', 'ACCIDENTAL')) else 'UNCLEAR' for i in vis}
    print(f'pair {c1}/{c2}:')
    for g in ('complete', 'truncated_impl_partly_visible', 'no_impl_visible'):
        ids = [i for i in vis if vis[i] == g]
        print(f'  {g:32s} n={len(ids):3d} final {dict(collections.Counter(fin[i] for i in ids))}')
