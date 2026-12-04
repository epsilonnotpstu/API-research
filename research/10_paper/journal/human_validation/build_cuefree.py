"""HV amendment 1, A1 (approved by the project owner on 2026-12-05): add the cue-free arm to the existing kit.
Population: analysis/items.csv rows with direction SPEC/IMPL, not in the main 120 or the 10 calibration items (key/hv_key.csv),
whose direction-blind proposition was judged SAME by the primary matcher and contains no banned cue (E14 regex):
  X items: writer W1 (e8_write/props_W1.csv), matcher J1 (e8_match);  W items: W2 / J2 (e8b_*);  V/U/Q items: W3 / J3 (e14_*).
Draw: 24 items, proportional by sample (largest remainder) over the eligible pool, random.Random('hv-cuefree-20261205:' + sample).
Ids F01..F24 in HMAC(existing salt) order. Material: the same contract/impl files as the main kit; the proposition shown is the blind one.
Writes kit/F01..F24/, kit/cuefree_items.csv, kit/annotator_A_cuefree.csv, kit/annotator_B_cuefree.csv, kit/adjudication_cuefree.csv,
key/hv_cuefree_key.csv. Refuses to overwrite. Run: /usr/bin/python3 -I -B build_cuefree.py"""
import csv, hashlib, hmac, random, re, shutil, sys
from pathlib import Path

H = Path(__file__).resolve().parent; KIT = H / 'kit'; KEY = H / 'key'
ITEMS = H.parent / 'analysis/items.csv'; E = H.parents[2] / '08_experiments/E2_labelling'
PKG = {'X_E7': 'e7_blind', 'W_T47': 'e8b_blind', 'V_E10': 'e10_blind', 'U_E12': 'e12_blind', 'Q_E13': 'e13_blind'}
N = 24
SHEET = ['item_id', 'divergence_kind', 'contract_specificity', 'confidence', 'note']
# verbatim copy of 08_experiments/E14_blindall/score_e14.py CUE (frozen there)
CUE = re.compile(r"\b(omit\w*|never|missing|lack\w*|ignor\w*|forg[eo]t\w*|fail\w*|without|unhandled|does not (?:handle|check|set|map|validate|read)|"
                 r"no (?:mapping|handler|check|validation)|null|exception|crash\w*|oversight|cause[sd]?|because|since|deliberate\w*|accidental\w*|"
                 r"intentional\w*|forgot|bug|wrong|correct|incorrect|should|mistake)\b", re.I)


def rd(p):
    return {r['item_id'].strip(): r for r in csv.DictReader(open(p, newline='', encoding='utf-8-sig'))}


def blind_props():
    """item_id -> (proposition, match) for every sample."""
    out = {}
    for w, m in ((E / 'e8_write/props_W1.csv', E / 'e8_match/match_J1.csv'), (E / 'e8b_write/props_W2.csv', E / 'e8b_match/match_J2.csv')):
        P, M = rd(w), rd(m)
        for i, r in P.items(): out[i] = (r['proposition'].strip(), (M.get(i, {}).get('match') or 'NONE').strip().upper())
    P = {}
    for b in sorted(E.glob('e14_write_b*')):
        if (b / 'props_W3.csv').exists(): P.update(rd(b / 'props_W3.csv'))
    M = rd(E / 'e14_match/match_J3.csv')
    for i, r in P.items(): out[i] = (r['proposition'].strip(), (M.get(i, {}).get('match') or 'NONE').strip().upper())
    return out


def main():
    if (KEY / 'hv_cuefree_key.csv').exists() or (KIT / 'cuefree_items.csv').exists(): sys.exit('refuse: cue-free arm exists')
    salt = (KEY / 'hv_salt.txt').read_text().strip()
    used = {(r['sample'], r['item_id']) for r in csv.DictReader(open(KEY / 'hv_key.csv', encoding='utf-8'))}
    pop = [r for r in csv.DictReader(open(ITEMS, encoding='utf-8')) if r['direction'] in ('SPEC', 'IMPL')]
    bp = blind_props()
    elig = [r for r in pop if (r['sample'], r['item_id']) not in used and r['item_id'] in bp
            and bp[r['item_id']][1] == 'SAME' and bp[r['item_id']][0].upper() not in ('', 'NONE') and not CUE.search(bp[r['item_id']][0])]
    by = {s: sorted(r['item_id'] for r in elig if r['sample'] == s) for s in PKG}
    tot = sum(len(v) for v in by.values())
    if tot < N: sys.exit(f'only {tot} eligible items')
    quota = {s: N * len(v) / tot for s, v in by.items()}; alloc = {s: int(q) for s, q in quota.items()}
    for s in sorted(by, key=lambda s: (-(quota[s] - alloc[s]), s)):
        if sum(alloc.values()) >= N: break
        alloc[s] += 1
    ids = [(s, i) for s in sorted(by) for i in random.Random('hv-cuefree-20261205:' + s).sample(by[s], alloc[s])]
    order = sorted(ids, key=lambda x: hmac.new(bytes.fromhex(salt), f'cuefree:{x[0]}:{x[1]}'.encode(), hashlib.sha256).hexdigest())
    meta = {(r['sample'], r['item_id']): r for r in pop}
    pk = {}
    for s, p in PKG.items():
        for r in csv.DictReader(open(E / p / 'items.csv', encoding='utf-8')): pk[(s, r['item_id'])] = r
    rows, keyrows = [], []
    for n, (s, i) in enumerate(order, 1):
        new = f'F{n:02d}'; shutil.copytree(E / PKG[s] / i, KIT / new)
        rows.append({'item_id': new, 'repo': pk[(s, i)]['repo'], 'operation': pk[(s, i)]['operation'], 'proposition': bp[i][0]})
        keyrows.append({'hv_id': new, 'sample': s, 'item_id': i, 'repo': meta[(s, i)]['repo'], 'cluster': meta[(s, i)]['cluster']})
    with open(KIT / 'cuefree_items.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['item_id', 'repo', 'operation', 'proposition'], lineterminator='\n'); w.writeheader(); w.writerows(rows)
    for who in ('A', 'B'):
        with open(KIT / f'annotator_{who}_cuefree.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(SHEET)
            for r in rows: w.writerow([r['item_id'], '', '', '', ''])
    with open(KIT / 'adjudication_cuefree.csv', 'w', newline='', encoding='utf-8') as f:
        csv.writer(f, lineterminator='\n').writerow(['item_id', 'divergence_kind', 'reason'])
    with open(KEY / 'hv_cuefree_key.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(keyrows[0]), lineterminator='\n'); w.writeheader(); w.writerows(keyrows)
    print('eligible', {s: len(v) for s, v in by.items()}, '| alloc', alloc, '| cue-free items', len(rows))


if __name__ == '__main__':
    main()
