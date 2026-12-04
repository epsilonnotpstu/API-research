"""POST HOC (2026-12-05; Review 3 M1 and M3). For each of the 223 journal items, compare the files changed by the developer's
fix commit (fix_meta.csv, from local clones) with the files in the item's blind package (contract/ and impl/ trees).
(1) Mechanical direction check: does the fix touch a file present in the package's contract/ tree (C) and/or in its impl/ tree (I)?
    Expected: SPEC fixes touch C; IMPL fixes touch I. Annotation-style contracts can put the same file in both trees.
(2) Package coverage by direction x kind: is the fix-touched implementation file inside the package (a possible location leak)?
Output: coverage_items.csv and stdout (save as coverage_output.txt). Run from this folder: /usr/bin/python3 -I -B coverage.py"""
import csv, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE.parents[2]
PKG = {'X_E7': 'e7_blind', 'W_T47': 'e8b_blind', 'V_E10': 'e10_blind', 'U_E12': 'e12_blind', 'Q_E13': 'e13_blind'}
items = list(csv.DictReader(open(HERE.parent / 'analysis/items.csv', encoding='utf-8')))
meta = {r['fix_commit']: r for r in csv.DictReader(open(HERE / 'fix_meta.csv', encoding='utf-8'))}
def tree(d):
    return {str(p.relative_to(d)) for p in d.rglob('*') if p.is_file()} if d.is_dir() else set()
def is_test(p):
    q = p.lower(); return '/test/' in q or '/tests/' in q or q.endswith('_test.go') or 'test' in q.rsplit('/', 1)[-1].lower()
rows = []
for it in items:
    d = R / '08_experiments/E2_labelling' / PKG[it['sample']] / it['item_id']
    C, I = tree(d / 'contract'), tree(d / 'impl')
    F = set(filter(None, meta[it['fix_commit']]['changed_files'].split('|')))
    Fn = {f for f in F if not is_test(f)}
    rows.append(dict(sample=it['sample'], item_id=it['item_id'], direction=it['direction'], gpt_kind=it['gpt_kind'], contract_kind=it['contract_kind'],
                     pkg_found=int(d.is_dir()), n_contract=len(C), n_impl=len(I), fix_files=len(F),
                     touch_contract=int(bool(Fn & C)), touch_impl=int(bool(Fn & I)), touch_both_tree_same_file=int(bool(Fn & C & I)),
                     fix_nontest_outside_pkg=len(Fn - C - I)))
with open(HERE / 'coverage_items.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
print('POST HOC coverage / mechanical direction check; items', len(rows), 'packages found', sum(r['pkg_found'] for r in rows))
def pct(a, b): return f'{a}/{b} ({a / b:.2f})' if b else f'{a}/0'
for dirn in ('SPEC', 'IMPL', 'BOTH'):
    S = [r for r in rows if r['direction'] == dirn]
    if not S: continue
    print(f'\n[{dirn}] n={len(S)}: fix touches package contract/ {pct(sum(r["touch_contract"] for r in S), len(S))}; '
          f'package impl/ {pct(sum(r["touch_impl"] for r in S), len(S))}; same file in both trees {pct(sum(r["touch_both_tree_same_file"] for r in S), len(S))}')
    pat = collections.Counter((r['touch_contract'], r['touch_impl']) for r in S)
    print('   (touch_contract, touch_impl) patterns:', dict(sorted(pat.items())))
    for k in ('DELIBERATE', 'ACCIDENTAL', 'UNCLEAR'):
        K = [r for r in S if r['gpt_kind'] == k]
        if K: print(f'   {k:10s} n={len(K):3d}: touch impl/ {pct(sum(r["touch_impl"] for r in K), len(K))}; touch contract/ {pct(sum(r["touch_contract"] for r in K), len(K))}')
# mechanical direction rule on file-based contracts only (contract file not also in impl tree)
fb = [r for r in rows if r['direction'] in ('SPEC', 'IMPL') and not r['touch_both_tree_same_file']]
agree = sum((r['direction'] == 'SPEC' and r['touch_contract'] and not r['touch_impl']) or (r['direction'] == 'IMPL' and r['touch_impl'] and not r['touch_contract']) for r in fb)
amb = sum(r['touch_contract'] == r['touch_impl'] for r in fb)
print(f'\nMechanical rule (contract-only touch => SPEC, impl-only touch => IMPL) on {len(fb)} items: agrees with key {agree}; '
      f'ambiguous (both or neither touched) {amb}; contradicts {len(fb) - agree - amb}')
bad = [r for r in fb if (r['direction'] == 'SPEC' and r['touch_impl'] and not r['touch_contract']) or (r['direction'] == 'IMPL' and r['touch_contract'] and not r['touch_impl'])]
print('   contradicting items:', [(r['item_id'], r['direction']) for r in bad])
# package size by direction x kind (could a coder read direction from how focused the package is?)
import statistics as st
print('\nPackage size (files) by direction x GPT kind: median n_impl / median n_contract')
for dirn in ('SPEC', 'IMPL'):
    for k in ('DELIBERATE', 'ACCIDENTAL'):
        K = [r for r in rows if r['direction'] == dirn and r['gpt_kind'] == k]
        if K: print(f'   {dirn} {k:10s} n={len(K):3d}: n_impl median {st.median(r["n_impl"] for r in K)} (mean {st.mean(r["n_impl"] for r in K):.1f}); n_contract median {st.median(r["n_contract"] for r in K)}')
