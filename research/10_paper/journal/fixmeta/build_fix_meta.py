"""Build fix_meta.csv: one row per distinct fix commit of the 223 journal items, from the local bare clones (no network).
Columns: fix_commit, repo, owner_repo, parents, commit_date (committer, ISO), author_date, subject, changed_files (|-joined, --no-renames).
Run: /usr/bin/python3 -I -B build_fix_meta.py [--upstream DIR]   (from this folder). Reads ../analysis/items.csv (direction is not used)."""
import argparse, csv, os, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
def git(gd, *a):
    env = dict(os.environ, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL='/dev/null', GIT_TERMINAL_PROMPT='0')
    r = subprocess.run(['git', '--no-pager', '-c', 'core.hooksPath=/dev/null', '-c', 'core.fsmonitor=false', '--git-dir=' + str(gd), *a],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, text=True)
    return r.returncode, r.stdout
def owner(gd):
    rc, url = git(gd, 'config', '--get', 'remote.origin.url'); url = url.strip()
    m = re.search(r'github\.com[:/]+([^/]+/[^/]+?)(?:\.git)?/?$', url)
    return m.group(1) if m else url
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--upstream', default='/run/media/afridi/Shared Data/api_research_upstream'); a = ap.parse_args()
    items = list(csv.DictReader(open(HERE.parent / 'analysis/items.csv', newline='', encoding='utf-8')))
    fixes = sorted({(r['repo'], r['fix_commit']) for r in items})
    out = []
    for repo, sha in fixes:
        gd = Path(a.upstream) / (repo + '.git')
        row = dict(fix_commit=sha, repo=repo, owner_repo='', parents='', commit_date='', author_date='', subject='', changed_files='', status='')
        if not gd.is_dir(): row['status'] = 'NO_CLONE'; out.append(row); continue
        row['owner_repo'] = owner(gd)
        rc, s = git(gd, 'show', '-s', '--format=%P%x09%cI%x09%aI%x09%s', sha)
        if rc: row['status'] = 'MISSING_COMMIT'; out.append(row); continue
        p, cd, ad, subj = (s.rstrip('\n').split('\t', 3) + ['', '', '', ''])[:4]
        rc, f = git(gd, 'diff-tree', '--no-commit-id', '-r', '--name-only', '--no-renames', '-m', '--first-parent', sha)
        files = sorted({x for x in f.splitlines() if x.strip()})
        row.update(parents=p, commit_date=cd, author_date=ad, subject=subj, changed_files='|'.join(files), status='OK')
        out.append(row)
    with open(HERE / 'fix_meta.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator='\n'); w.writeheader(); w.writerows(out)
    from collections import Counter
    print('fixes', len(out), Counter(r['status'] for r in out))
if __name__ == '__main__':
    main()
