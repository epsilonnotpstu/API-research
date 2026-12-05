"""Provenance: map every commit (current main, and the pre-2026-11-23 originals from the backup bundle) to the
server-side time GitHub first received it, from the repository activity log (gh api repos/<owner>/<repo>/activity).
Usage (repo root): git fetch <backup.bundle> '+refs/heads/*:refs/provenance-old/*'
                   /usr/bin/python3 -I research/10_paper/journal/provenance/push_times.py <activity.json> > push_times.tsv"""
import json, subprocess, sys
acts = sorted(json.loads(open(sys.argv[1]).read().replace('][', ',')), key=lambda x: x['timestamp'])
git = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True).stdout.split()
first = {}
for x in acts:
    if x['activity_type'] not in ('push', 'force_push', 'branch_creation'): continue
    rng = [x['after']] + (['^' + x['before']] if not x['before'].startswith('0000') and x['activity_type'] != 'force_push' else [])
    for c in git('rev-list', *rng): first.setdefault(c, (x['timestamp'], x['activity_type'], x['ref']))
print('commit\tgithub_first_received_utc\tvia\tref\tcommitter_date\tsubject')
for c in git('rev-list', '--all'):
    meta = subprocess.run(['git', 'log', '-1', '--format=%cI\t%s', c], capture_output=True, text=True).stdout.strip()
    t = first.get(c, ('', '', ''))
    print(f'{c}\t{t[0]}\t{t[1]}\t{t[2]}\t{meta}')
