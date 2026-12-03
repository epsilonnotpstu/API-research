"""Build E14 packages (E14_PLAN.md). Writer packages now; match/code packages after the writer outputs exist (--stage match|code).
Run from 08_experiments: /usr/bin/python3 -I -B E14_blindall/build_e14.py --stage write|match|code"""
import argparse, csv, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; E = R / 'E2_labelling'; K = R / 'E7_mining/key'; H = Path(__file__).resolve().parent
SETS = (('e10_key.csv', 'e10_blind'), ('e12_key.csv', 'e12_blind'), ('e13_key.csv', 'e13_blind')); BATCH = 14

def rd(p): return {r['item_id']: r for r in csv.DictReader(open(p, newline='', encoding='utf-8-sig'))}

def items():
    out = []
    for kf, pkg in SETS:
        key = rd(K / kf); props = rd(E / pkg / 'items.csv')
        out += [(i, pkg, props[i]) for i in sorted(key) if key[i].get('set', 'new') == 'new']
    return out

def main():
    st = argparse.ArgumentParser(); st.add_argument('--stage', required=True, choices=('write', 'match', 'code')); a = st.parse_args()
    its = items(); batches = [its[k:k + BATCH] for k in range(0, len(its), BATCH)]
    if a.stage == 'write':
        for n, b in enumerate(batches, 1):
            d = E / f'e14_write_b{n}'
            if d.exists(): sys.exit(f'refuse: {d} exists')
            d.mkdir()
            for i, pkg, _ in b:
                for sub in ('contract', 'impl'): shutil.copytree(E / pkg / i / sub, d / i / sub)
            with open(d / 'items.csv', 'w', newline='') as f:
                w = csv.writer(f, lineterminator='\n'); w.writerow(['item_id', 'repo', 'operation'])
                for i, _, p in b: w.writerow([i, p['repo'], p['operation']])
            shutil.copy2(H / 'TASK_WRITE_E14.md', d / 'TASK_WRITE.md')
        print('write packages', len(batches), 'items', len(its))
    elif a.stage == 'match':
        W = {}
        for b in sorted(E.glob('e14_write_b*')): W.update(rd(b / 'props_W3.csv'))
        d = E / 'e14_match'
        if d.exists(): sys.exit('refuse: e14_match exists')
        d.mkdir()
        with open(d / 'pairs.csv', 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n'); w.writerow(['item_id', 'operation', 'proposition_A', 'proposition_B'])
            for i, _, p in its: w.writerow([i, p['operation'], p['proposition'], W[i]['proposition']])
        shutil.copy2(H / 'TASK_MATCH.md', d / 'TASK_MATCH.md'); print('match package', len(its))
    else:
        W = {}
        for b in sorted(E.glob('e14_write_b*')): W.update(rd(b / 'props_W3.csv'))
        keep = [(i, pkg, p) for i, pkg, p in its if W[i]['proposition'].strip().upper() not in ('NONE', '')]
        cb = [keep[k:k + BATCH] for k in range(0, len(keep), BATCH)]
        for n, b in enumerate(cb, 1):
            d = E / f'e14_code_b{n}'
            if d.exists(): sys.exit(f'refuse: {d} exists')
            d.mkdir()
            for i, pkg, _ in b:
                for sub in ('contract', 'impl'): shutil.copytree(E / pkg / i / sub, d / i / sub)
            with open(d / 'items.csv', 'w', newline='') as f:
                w = csv.writer(f, lineterminator='\n'); w.writerow(['item_id', 'repo', 'operation', 'proposition'])
                for i, _, p in b: w.writerow([i, p['repo'], p['operation'], W[i]['proposition']])
            shutil.copy2(H / 'TASK_CODE.md', d / 'TASK_CODE.md')
        print('code packages', len(cb), 'items', len(keep))

if __name__ == '__main__': main()
