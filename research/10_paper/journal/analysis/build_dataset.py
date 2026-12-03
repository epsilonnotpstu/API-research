"""Journal re-analysis, step 1 (post hoc, NOT pre-registered): build one item-level dataset from the frozen R1 keys and blind codes.
Confirmatory new-item samples only (disjoint items): X = E7 new items, W = T47 (E8b coding of new items), V = E10, U = E12, Q = E13.
Per item: sample, item_id, repo, fix cluster, truth direction (SPEC/IMPL; BOTH kept with flag), GPT final kind, Claude final kind
(E11 for X/W/V, E12 K3/K4, E13 K5/K6), proposition text (for mechanical baselines), contract_kind, mismatch_type.
Final kind = agreement of the two coders of a family, else UNCLEAR (same rule as the frozen scorers). Read-only.
Run: /usr/bin/python3 -I -B build_dataset.py  -> items.csv next to this file"""
import csv, sys
from pathlib import Path
csv.field_size_limit(sys.maxsize)

R = Path(__file__).resolve().parents[3] / '08_experiments'; K = R / 'E7_mining/key'; E = R / 'E2_labelling'
OUT = Path(__file__).with_name('items.csv')
KINDS = ('DELIBERATE', 'ACCIDENTAL', 'UNCLEAR')
SETS = [  # sample, key, accepted, GPT package, GPT coders, Claude package glob, Claude coders
    ('X_E7', 'e7_key.csv', 'accepted_full.csv', 'e7_blind', ('C1', 'C2'), 'e11_b*', ('K1', 'K2')),
    ('W_T47', 'e8b_key.csv', 'accepted_full_t47.csv', 'e8b_blind', ('C7', 'C8'), 'e11_b*', ('K1', 'K2')),
    ('V_E10', 'e10_key.csv', 'accepted_full_t48.csv', 'e10_blind', ('C9', 'C10'), 'e11_b*', ('K1', 'K2')),
    ('U_E12', 'e12_key.csv', 'accepted_full_t49.csv', 'e12_blind', ('C11', 'C12'), 'e12_k*', ('K3', 'K4')),
    ('Q_E13', 'e13_key.csv', 'accepted_full_t50.csv', 'e13_blind', ('C13', 'C14'), 'e13_kb*', ('K5', 'K6')),
]


def rd(p):
    return {r['item_id']: r for r in csv.DictReader(open(p, newline='', encoding='utf-8'))}


def merged(pattern, name):
    d = {}
    for b in sorted(E.glob(pattern)):
        if (b / name).exists(): d.update(rd(b / name))
    return d


def fin(a, b, i):
    x = a.get(i, {}).get('divergence_kind', '').strip().upper(); y = b.get(i, {}).get('divergence_kind', '').strip().upper()
    return x if x == y and x in KINDS else 'UNCLEAR'


def main():
    rows = []
    for s, kf, af, pkg, (g1, g2), cpat, (h1, h2) in SETS:
        key = rd(K / kf); acc = rd(K / af)
        G1, G2 = rd(E / pkg / f'codes_{g1}.csv'), rd(E / pkg / f'codes_{g2}.csv')
        H1, H2 = merged(cpat, f'codes_{h1}.csv'), merged(cpat, f'codes_{h2}.csv')
        for i, r in sorted(key.items()):
            if r.get('set', 'new') != 'new': continue
            d = r['truth_direction'].strip().upper()
            a = acc.get(i, {})
            prop = a.get('proposition') or a.get('proposition_text') or a.get('mismatch') or ''
            rows.append({'sample': s, 'item_id': i, 'repo': r['repo'].split('/')[-1], 'cluster': f'{s}:{a.get("candidate_id", r["fix_commit"])}',
                         'fix_commit': r['fix_commit'], 'direction': d, 'gpt_kind': fin(G1, G2, i), 'claude_kind': fin(H1, H2, i) if H1 else '',
                         'contract_kind': r.get('contract_kind', ''), 'mismatch_type': r.get('mismatch_type', ''), 'confidence': r.get('confidence', ''),
                         'proposition': prop.replace('\n', ' ')})
    with open(OUT, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    import collections
    for s in [x[0] for x in SETS]:
        rr = [r for r in rows if r['sample'] == s]
        print(s, len(rr), dict(collections.Counter(r['direction'] for r in rr)), 'gpt', dict(collections.Counter(r['gpt_kind'] for r in rr)),
              'claude', dict(collections.Counter(r['claude_kind'] for r in rr)), 'prop?', sum(bool(r['proposition']) for r in rr))


if __name__ == '__main__':
    main()
