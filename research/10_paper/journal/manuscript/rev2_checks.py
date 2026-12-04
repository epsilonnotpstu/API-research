"""Revision-2 descriptive checks (POST HOC, descriptive only; answers Review 3 minors 10, 14, 15, 22 and M6.1).
Read-only inputs: analysis/items.csv, fixmeta/fix_meta.csv, 08_experiments/E2_labelling/e14_match/match_J3.csv, match_J4.csv.
Run: /usr/bin/python3 -I -B rev2_checks.py > rev2_checks_output.txt   (from any directory; paths are resolved from this file).
No kind x direction table is computed for the post-release subset (that is the pending pre-registered test H-C4)."""
import collections, csv, sys
from pathlib import Path
csv.field_size_limit(sys.maxsize)
J = Path(__file__).resolve().parent.parent          # 10_paper/journal
R = J.parent.parent                                  # research root
items = list(csv.DictReader(open(J / 'analysis/items.csv', newline='', encoding='utf-8')))
fm = {r['fix_commit']: r for r in csv.DictReader(open(J / 'fixmeta/fix_meta.csv', newline='', encoding='utf-8'))}


def rdiff(rows, kcol):
    d = [r for r in rows if r[kcol] == 'DELIBERATE' and r['direction'] in ('SPEC', 'IMPL')]
    a = [r for r in rows if r[kcol] == 'ACCIDENTAL' and r['direction'] in ('SPEC', 'IMPL')]
    ds, as_ = sum(r['direction'] == 'SPEC' for r in d), sum(r['direction'] == 'SPEC' for r in a)
    return ds, len(d), as_, len(a), (ds / len(d) - as_ / len(a))


print('1. LEAVE-ONE-REPOSITORY-OUT pooled risk difference (all samples pooled; item level)')
for k in ('gpt_kind', 'claude_kind'):
    ds, nd, as_, na, rd0 = rdiff(items, k)
    loo = []
    for repo in sorted(set(r['repo'] for r in items)):
        x = rdiff([r for r in items if r['repo'] != repo], k)
        loo.append((x[4], repo, x))
    loo.sort()
    print(f'   {k}: full {ds}/{nd} vs {as_}/{na}, RD {rd0:.3f}; LOO RD range {loo[0][0]:.3f} (without {loo[0][1]}: {loo[0][2][0]}/{loo[0][2][1]} vs {loo[0][2][2]}/{loo[0][2][3]})'
          f' to {loo[-1][0]:.3f} (without {loo[-1][1]}); {len(loo)} repositories')

print('\n2. ITEMS PER SAMPLE FROM REPOSITORIES THAT ALSO OCCUR IN ANOTHER SAMPLE')
rs = collections.defaultdict(set)
for r in items:
    rs[r['repo']].add(r['sample'])
for s in ('X_E7', 'W_T47', 'V_E10', 'U_E12', 'Q_E13'):
    rows = [r for r in items if r['sample'] == s]
    sh = [r for r in rows if len(rs[r['repo']]) > 1]
    print(f'   {s}: {len(sh)}/{len(rows)} items from {len(set(r["repo"] for r in sh))} shared repositories')
print(f'   all: {sum(len(rs[r["repo"]]) > 1 for r in items)}/{len(items)} items; shared repositories {sum(len(v) > 1 for v in rs.values())}/{len(rs)}')

print('\n3. FIX-DATE DISTRIBUTION (committer date, fix_meta.csv) and size of S-post (after 2024-09-19, the latest model release in CONTAM_PLAN)')
sp = [r for r in items if r['direction'] in ('SPEC', 'IMPL')]
date = {r['item_id'] + r['sample']: fm[r['fix_commit']]['commit_date'][:10] for r in sp if r['fix_commit'] in fm}
print(f'   SPEC/IMPL items {len(sp)}; dated {len(date)}')
ds = sorted(date.values())
print(f'   earliest {ds[0]}; median {ds[len(ds) // 2]}; latest {ds[-1]}')
print('   by year:', dict(sorted(collections.Counter(d[:4] for d in ds).items())))
post = [r for r in sp if date.get(r['item_id'] + r['sample'], '') > '2024-09-19']
print(f'   S-post: {len(post)}/{len(sp)} items; {len(set(r["fix_commit"] for r in post))} fixes; {len(set(r["repo"] for r in post))} repositories')
print('   S-post by sample:', dict(collections.Counter(r['sample'] for r in post)))
print('   (kind x direction on S-post deliberately not computed: pending pre-registered H-C4)')

print('\n4. E14 (S3-S5): SAME rate by ORIGINAL GPT kind; matcher agreement on DIFFERENT')
E = R / '08_experiments/E2_labelling/e14_match'
def rdm(p):
    return {r['item_id'].strip(): (r.get('match') or 'NONE').strip().upper() for r in csv.DictReader(open(p, newline='', encoding='utf-8-sig'))}
j3, j4 = rdm(E / 'match_J3.csv'), rdm(E / 'match_J4.csv')
s35 = [r for r in items if r['sample'] in ('V_E10', 'U_E12', 'Q_E13')]
for k in ('DELIBERATE', 'ACCIDENTAL', 'UNCLEAR'):
    rows = [r for r in s35 if r['gpt_kind'] == k]
    n_same = sum(j3.get(r['item_id'], 'NONE') == 'SAME' for r in rows)
    print(f'   original GPT kind {k}: SAME {n_same}/{len(rows)}')
ids = [r['item_id'] for r in s35]
d3 = [i for i in ids if j3.get(i, 'NONE') == 'DIFFERENT']
print(f'   J3 DIFFERENT {len(d3)}; of these J4 DIFFERENT {sum(j4.get(i, "NONE") == "DIFFERENT" for i in d3)}, J4 other {dict(collections.Counter(j4.get(i, "NONE") for i in d3 if j4.get(i, "NONE") != "DIFFERENT"))}')
d4 = [i for i in ids if j4.get(i, 'NONE') == 'DIFFERENT']
print(f'   J4 DIFFERENT {len(d4)}; both DIFFERENT {len(set(d3) & set(d4))}')
