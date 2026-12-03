"""Create R1_open_models_bundle.zip for Google Colab: the 222 confirmatory item folders (contract/, impl/), each package's items.csv,
TASK_CODE.md, ../analysis/items.csv and the open-model scripts, in the repository layout run_kind_coder.py expects.
Run: /usr/bin/python3 -I -B make_colab_bundle.py  (writes the zip next to this file; upstream excerpts -> keep the zip private)"""
import csv, zipfile
from pathlib import Path
H = Path(__file__).resolve().parent; R = H.parents[2]; E = R / '08_experiments/E2_labelling'
PKG = {'X_E7': 'e7_blind', 'W_T47': 'e8b_blind', 'V_E10': 'e10_blind', 'U_E12': 'e12_blind', 'Q_E13': 'e13_blind'}
items = [r for r in csv.DictReader(open(H.parent / 'analysis/items.csv', encoding='utf-8')) if r['direction'] in ('SPEC', 'IMPL')]
z = zipfile.ZipFile(H / 'R1_open_models_bundle.zip', 'w', zipfile.ZIP_DEFLATED); n = 0
def add(p):
    global n
    z.write(p, Path('research') / p.relative_to(R)); n += 1
for pkg in PKG.values(): add(E / pkg / 'items.csv')
add(E / 'e13_blind/TASK_CODE.md')
for r in items:
    for f in sorted((E / PKG[r['sample']] / r['item_id']).rglob('*')):
        if f.is_file(): add(f)
add(H.parent / 'analysis/items.csv')
for f in ('run_kind_coder.py', 'score_om.py', 'OM_PLAN.md', 'om_plan_freeze.sha256'): add(H / f)
z.close(); print('files', n, '->', H / 'R1_open_models_bundle.zip')
