"""Journal WP5 (post hoc, descriptive): mining funnel and selection checks.
(1) Per mining round, review decisions by reason code; ratio of BOTH_CHANGED_TO_NEW_BEHAVIOUR rejections to accepted candidates.
(2) Miner confidence by truth direction (Reviewer 2) and the kind x direction association within confidence strata.
Run: /usr/bin/python3 -I -B selection.py > selection_output.txt"""
import collections, csv, math, sys
from pathlib import Path
csv.field_size_limit(sys.maxsize)
K = Path(__file__).resolve().parents[3] / '08_experiments/E7_mining/key'
ROUNDS = [('T45/T46 (E7)', 'review_decisions2.csv'), ('T47', 'review_decisions_t47.csv'), ('T48 (E10)', 'review_decisions_t48.csv'),
          ('T49 (E12)', 'review_decisions_t49.csv'), ('T50 (E13)', 'review_decisions_t50.csv')]
tot = collections.Counter()
print('== (1) mining funnel by round (candidates reviewed, by reason code)')
for name, f in ROUNDS:
    rows = list(csv.DictReader(open(K / f, encoding='utf-8'))); c = collections.Counter(r['reason_code'] for r in rows); tot.update(c)
    acc, both = c['ACCEPT'], c['BOTH_CHANGED_TO_NEW_BEHAVIOUR']
    print(f'   {name}: reviewed {len(rows)}; ACCEPT {acc}; BOTH_CHANGED {both}; NO_PARENT_MISMATCH {c["NO_PARENT_MISMATCH"]}; '
          f'NOT_CONTRACT_RELATED {c["NOT_CONTRACT_RELATED"]}; other {len(rows)-acc-both-c["NO_PARENT_MISMATCH"]-c["NOT_CONTRACT_RELATED"]}')
print(f'   TOTAL: {sum(tot.values())} reviewed; {dict(tot.most_common())}')
a, b = tot['ACCEPT'], tot['BOTH_CHANGED_TO_NEW_BEHAVIOUR']
print(f'   BOTH_CHANGED rejections vs accepted candidates: {b} vs {a} -> {b/(a+b):.2f} of mismatch-resolving candidates changed both sides to a new behaviour')
print('\n== (2) miner confidence by direction, and association within strata (GPT final kinds)')
D = [r for r in csv.DictReader(open(Path(__file__).with_name('items.csv'), encoding='utf-8')) if r['direction'] in ('SPEC', 'IMPL')]
ct = collections.Counter((r['direction'], r['confidence']) for r in D)
for d in ('SPEC', 'IMPL'):
    n = sum(v for (dd, _), v in ct.items() if dd == d); print(f'   {d}: ' + ', '.join(f'conf {c}: {ct[(d, c)]} ({ct[(d, c)]/n:.0%})' for c in ('1', '2', '3')))
def lo(t):
    dS, dN, aS, aN = t; x, y, z, w = dS + .5, dN - dS + .5, aS + .5, aN - aS + .5
    e = math.log(x * w / (y * z)); s = math.sqrt(1/x + 1/y + 1/z + 1/w); return math.exp(e), math.exp(e - 1.96*s), math.exp(e + 1.96*s)
for c in ('2', '3'):
    s = [r for r in D if r['confidence'] == c and r['gpt_kind'] in ('DELIBERATE', 'ACCIDENTAL')]
    t = (sum(r['gpt_kind'] == 'DELIBERATE' and r['direction'] == 'SPEC' for r in s), sum(r['gpt_kind'] == 'DELIBERATE' for r in s),
         sum(r['gpt_kind'] == 'ACCIDENTAL' and r['direction'] == 'SPEC' for r in s), sum(r['gpt_kind'] == 'ACCIDENTAL' for r in s))
    o = lo(t); print(f'   miner confidence {c}: {t[0]}/{t[1]} vs {t[2]}/{t[3]}; OR {o[0]:.1f} [{o[1]:.1f}, {o[2]:.1f}]')
