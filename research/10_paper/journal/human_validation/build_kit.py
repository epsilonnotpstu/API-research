"""Build the human-validation kit (HV_PLAN.md). Read-only on the R1 packages; refuses to overwrite.
Population: analysis/items.csv rows with direction SPEC/IMPL (222). Main sample 120 (proportional by sample, seeded), calibration 10.
Output:
  kit/            -> give THIS folder to annotators: H001..H120/, C01..C10/ (contract/, impl/), items.csv, calibration_items.csv,
                     ANNOTATOR_GUIDE.md, annotator_A.csv, annotator_B.csv, adjudication.csv (templates)
  key/hv_key.csv  -> NOT for annotators: H/C id -> sample, original item id, repo, fix cluster
  key/hv_salt.txt
Run: /usr/bin/python3 -I -B build_kit.py"""
import csv, hashlib, hmac, random, secrets, shutil, sys
from pathlib import Path

H = Path(__file__).resolve().parent; KIT = H / 'kit'; KEY = H / 'key'
ITEMS = H.parent / 'analysis/items.csv'; E = H.parents[2] / '08_experiments/E2_labelling'
PKG = {'X_E7': 'e7_blind', 'W_T47': 'e8b_blind', 'V_E10': 'e10_blind', 'U_E12': 'e12_blind', 'Q_E13': 'e13_blind'}
N, NCAL = 120, 10
SHEET = ['item_id', 'divergence_kind', 'contract_specificity', 'confidence', 'note']


def main():
    if KIT.exists() or (KEY / 'hv_key.csv').exists(): sys.exit('refuse: kit/ or key/hv_key.csv exists')
    pop = [r for r in csv.DictReader(open(ITEMS, encoding='utf-8')) if r['direction'] in ('SPEC', 'IMPL')]
    by = {s: sorted(r['item_id'] for r in pop if r['sample'] == s) for s in PKG}
    tot = sum(len(v) for v in by.values()); quota = {s: N * len(v) / tot for s, v in by.items()}; alloc = {s: int(q) for s, q in quota.items()}
    for s in sorted(by, key=lambda s: (-(quota[s] - alloc[s]), s)):
        if sum(alloc.values()) >= N: break
        alloc[s] += 1
    main_ids = [(s, i) for s in sorted(by) for i in random.Random('hv-20261203:' + s).sample(by[s], alloc[s])]
    rest = sorted((s, i) for s in by for i in by[s] if (s, i) not in set(main_ids))
    cal_ids = random.Random('hv-calib-20261203').sample(rest, NCAL)
    KEY.mkdir(exist_ok=True); salt = secrets.token_hex(32); (KEY / 'hv_salt.txt').write_text(salt + '\n')
    order = sorted(main_ids, key=lambda x: hmac.new(bytes.fromhex(salt), f'{x[0]}:{x[1]}'.encode(), hashlib.sha256).hexdigest())
    meta = {(r['sample'], r['item_id']): r for r in pop}
    props = {}
    for s, p in PKG.items():
        for r in csv.DictReader(open(E / p / 'items.csv', encoding='utf-8')): props[(s, r['item_id'])] = r
    KIT.mkdir(); keyrows = []
    def put(new, s, i, rows):
        src = E / PKG[s] / i; dst = KIT / new; shutil.copytree(src, dst)
        pr = props[(s, i)]; rows.append({'item_id': new, 'repo': pr['repo'], 'operation': pr['operation'], 'proposition': pr['proposition']})
        keyrows.append({'hv_id': new, 'sample': s, 'item_id': i, 'repo': meta[(s, i)]['repo'], 'cluster': meta[(s, i)]['cluster']})
    main_rows, cal_rows = [], []
    for n, (s, i) in enumerate(order, 1): put(f'H{n:03d}', s, i, main_rows)
    for n, (s, i) in enumerate(cal_ids, 1): put(f'C{n:02d}', s, i, cal_rows)
    for name, rows in (('items.csv', main_rows), ('calibration_items.csv', cal_rows)):
        with open(KIT / name, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['item_id', 'repo', 'operation', 'proposition'], lineterminator='\n'); w.writeheader(); w.writerows(rows)
    for who in ('A', 'B'):
        with open(KIT / f'annotator_{who}.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(SHEET)
            for r in main_rows: w.writerow([r['item_id'], '', '', '', ''])
    with open(KIT / 'adjudication.csv', 'w', newline='', encoding='utf-8') as f:
        csv.writer(f, lineterminator='\n').writerow(['item_id', 'divergence_kind', 'reason'])
    shutil.copy2(H / 'ANNOTATOR_GUIDE.md', KIT / 'ANNOTATOR_GUIDE.md')
    with open(KEY / 'hv_key.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(keyrows[0]), lineterminator='\n'); w.writeheader(); w.writerows(keyrows)
    print('alloc', alloc, '| main', len(main_rows), '| calibration', len(cal_rows))


if __name__ == '__main__':
    main()
