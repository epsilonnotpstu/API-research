import csv, sys, collections
from pathlib import Path
csv.field_size_limit(sys.maxsize)
K = Path(__file__).resolve().parents[4] / '08_experiments/E7_mining/key'
print(sorted(p.name for p in K.iterdir()))
for f in ['review_decisions2.csv', 'review_decisions_t47.csv', 'review_decisions_t48.csv', 'review_decisions_t49.csv', 'review_decisions_t50.csv']:
    r = list(csv.DictReader(open(K / f, encoding='utf-8')))
    print(f, len(r), list(r[0].keys()))
    for k in r[0].keys():
        if 'cand' in k.lower() or k.lower() in ('sha', 'commit', 'rank', 'id', 'task', 'round', 'source'):
            vals = [x[k] for x in r]
            print('  ', k, 'unique', len(set(vals)), collections.Counter(vals).most_common(3) if len(set(vals)) < 10 else '')
print('--- unique-candidate reason sets, T49/T50')
for f in ['review_decisions_t49.csv', 'review_decisions_t50.csv']:
    r = list(csv.DictReader(open(K / f, encoding='utf-8')))
    by = collections.defaultdict(set)
    for x in r: by[x['candidate_id']].add(x['reason_code'])
    c = collections.Counter()
    for k, v in by.items():
        for code in v: c[code] += 1
    multi = collections.Counter(tuple(sorted(v)) for v in by.values() if len(v) > 1)
    print(f, 'candidates', len(by), dict(c), 'multi-reason', dict(multi))
