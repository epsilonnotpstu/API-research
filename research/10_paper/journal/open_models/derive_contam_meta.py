"""Derive contam_meta.csv (CONTAM_PLAN.md 'Metadata'; CONTAM_DEVIATIONS CD1) mechanically from ../fixmeta/fix_meta.csv:
one row per distinct fix_commit of the 222 SPEC/IMPL items; columns fix_commit, owner_repo, commit_date (committer), subject, changed_files.
/usr/bin/python3 -I -B derive_contam_meta.py"""
import csv
from pathlib import Path
H = Path(__file__).resolve().parent
fixes = {r['fix_commit'] for r in csv.DictReader(open(H.parent / 'analysis/items.csv', encoding='utf-8')) if r['direction'] in ('SPEC', 'IMPL')}
meta = {r['fix_commit']: r for r in csv.DictReader(open(H.parent / 'fixmeta/fix_meta.csv', encoding='utf-8'))}
cols = ['fix_commit', 'owner_repo', 'commit_date', 'subject', 'changed_files']
with open(H / 'contam_meta.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n'); w.writeheader()
    for c in sorted(fixes):
        if c in meta and meta[c]['status'] == 'OK': w.writerow({k: meta[c][k] for k in cols})
print('fixes', len(fixes), 'rows', sum(1 for c in fixes if c in meta and meta[c]['status'] == 'OK'))
