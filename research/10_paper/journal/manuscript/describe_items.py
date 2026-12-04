"""Manuscript support (post hoc, descriptive only; no inferential claims). Reads ../analysis/items.csv (built by build_dataset.py).
Prints: per-sample sizes (items, repos, fix clusters, directions); distribution of items per repository and per fix cluster;
kind x direction by contract surface (annotations vs spec file), GPT final kinds; ACCIDENTAL->SPEC and DELIBERATE->IMPL counts per sample.
Run: /usr/bin/python3 -I -B describe_items.py > describe_items_output.txt"""
import csv, collections
from pathlib import Path

D = list(csv.DictReader(open(Path(__file__).resolve().parent.parent / 'analysis' / 'items.csv', encoding='utf-8')))
S = ['X_E7', 'W_T47', 'V_E10', 'U_E12', 'Q_E13']


def tab(rows, k='gpt_kind'):
    dS = sum(r[k] == 'DELIBERATE' and r['direction'] == 'SPEC' for r in rows)
    dN = sum(r[k] == 'DELIBERATE' and r['direction'] in ('SPEC', 'IMPL') for r in rows)
    aS = sum(r[k] == 'ACCIDENTAL' and r['direction'] == 'SPEC' for r in rows)
    aN = sum(r[k] == 'ACCIDENTAL' and r['direction'] in ('SPEC', 'IMPL') for r in rows)
    return dS, dN, aS, aN


print('== (1) per-sample sizes')
for s in S + ['ALL']:
    rr = D if s == 'ALL' else [r for r in D if r['sample'] == s]
    dirs = collections.Counter(r['direction'] for r in rr)
    g = collections.Counter(r['gpt_kind'] for r in rr); c = collections.Counter(r['claude_kind'] for r in rr)
    print(f"   {s}: items {len(rr)}; repos {len({r['repo'] for r in rr})}; clusters {len({r['cluster'] for r in rr})}; "
          f"directions {dict(sorted(dirs.items()))}; gpt kinds {dict(sorted(g.items()))}; claude kinds {dict(sorted(c.items()))}")

print('\n== (2) items per repository (all samples pooled; a repository appearing in two samples is counted once)')
per_repo = collections.Counter(r['repo'] for r in D)
v = sorted(per_repo.values())
print(f"   repos {len(v)}; min {v[0]}; median {v[len(v)//2]}; max {v[-1]}; repos with >=10 items {sum(x >= 10 for x in v)}")
print('   histogram (items: repos):', dict(sorted(collections.Counter(v).items())))
print('\n== (3) items per fix cluster')
per_cl = collections.Counter(r['cluster'] for r in D)
w = sorted(per_cl.values())
print(f"   clusters {len(w)}; singletons {sum(x == 1 for x in w)}; max {w[-1]}; histogram {dict(sorted(collections.Counter(w).items()))}")

print('\n== (4) kind x direction by contract surface (GPT final kinds; all five samples)')
for ck in sorted({r['contract_kind'] for r in D}):
    rr = [r for r in D if r['contract_kind'] == ck]
    t = tab(rr)
    print(f"   {ck or '(blank)'}: items {len(rr)}; DELIB->SPEC {t[0]}/{t[1]}  ACCID->SPEC {t[2]}/{t[3]}")

ANN = {'annotations', 'jvm_annotation', 'jvm_annotations'}; SPF = {'openapi', 'spec_file'}
for lab, grp in (('MERGED code-first (annotation surface)', ANN), ('MERGED design-first (checked-in spec file)', SPF)):
    rr = [r for r in D if r['contract_kind'] in grp]; t = tab(rr); tc = tab(rr, 'claude_kind')
    print(f"   {lab}: items {len(rr)}; GPT DELIB->SPEC {t[0]}/{t[1]}  ACCID->SPEC {t[2]}/{t[3]}; "
          f"Claude DELIB->SPEC {tc[0]}/{tc[1]}  ACCID->SPEC {tc[2]}/{tc[3]}")

print('\n== (5) counter-examples per sample (GPT final kinds)')
for s in S:
    rr = [r for r in D if r['sample'] == s]
    a_spec = [r for r in rr if r['gpt_kind'] == 'ACCIDENTAL' and r['direction'] == 'SPEC']
    d_impl = [r for r in rr if r['gpt_kind'] == 'DELIBERATE' and r['direction'] == 'IMPL']
    print(f"   {s}: ACCIDENTAL->SPEC {len(a_spec)} items in {len({r['cluster'] for r in a_spec})} clusters "
          f"(mismatch types {dict(collections.Counter(r['mismatch_type'] for r in a_spec))}); "
          f"DELIBERATE->IMPL {len(d_impl)} items in {len({r['cluster'] for r in d_impl})} clusters")
print('\n== (6) worst-case UNCLEAR sensitivity (UNCLEAR SPEC items -> ACCIDENTAL arm, UNCLEAR IMPL items -> DELIBERATE arm; BOTH excluded)')
for k in ('gpt_kind', 'claude_kind'):
    rows = []
    for r in D:
        if r['direction'] not in ('SPEC', 'IMPL'): continue
        if r[k] == 'UNCLEAR':
            r = dict(r); r[k] = 'ACCIDENTAL' if r['direction'] == 'SPEC' else 'DELIBERATE'
        rows.append(r)
    t = tab(rows, k)
    print(f"   {k}: DELIB->SPEC {t[0]}/{t[1]}  ACCID->SPEC {t[2]}/{t[3]}; risk difference {t[0]/t[1]-t[2]/t[3]:.3f}")
print()
d_impl = [r for r in D if r['gpt_kind'] == 'DELIBERATE' and r['direction'] == 'IMPL']
print('   DELIBERATE->IMPL mismatch types (all):', dict(collections.Counter(r['mismatch_type'] for r in d_impl).most_common()))
d_spec = [r for r in D if r['gpt_kind'] == 'DELIBERATE' and r['direction'] == 'SPEC']
print('   DELIBERATE->SPEC mismatch types (all):', dict(collections.Counter(r['mismatch_type'] for r in d_spec).most_common()))
a_impl = [r for r in D if r['gpt_kind'] == 'ACCIDENTAL' and r['direction'] == 'IMPL']
print('   ACCIDENTAL->IMPL mismatch types (all):', dict(collections.Counter(r['mismatch_type'] for r in a_impl).most_common()))
