#!/usr/bin/python3
"""E15 packages. Run from 08_experiments with /usr/bin/python3 -I -B E15_ecosystems/build_e15.py --stage STAGE.

Stages (each refuses to overwrite):
  items  parent-state reading package E2_labelling/e15_blind (layout of e7/e10/e12/e13_blind: <ID>/contract/,
         <ID>/impl/, items.csv, README.md). Adapted from E7_mining/build_t50.py; reuses E7_mining/build.py's
         prepare() at run time. items.csv carries NO proposition: no miner-written text reaches a writer or coder.
  write  E14-style writer packages e15_write_b1..bN (items.csv: item_id, repo, operation; TASK_WRITE.md = E14's).
  match  e15_match/pairs.csv (A = miner's proposition from the private key, B = writer's); TASK_MATCH.md = E14's.
  code   e15_code_b1..bN with the writer's propositions only (NONE rows dropped); TASK_CODE.md = E14's.
  recode optional, non-confirmatory second-family re-coding (K11/K12): fresh copies e15_recode_b1..bN with the
         same items.csv and task as the code stage, so the re-coders never see K9/K10 outputs.
  verify recompute the items package and compare with disk byte for byte.
Private/upstream outputs and their ignore patterns (08_experiments/.gitignore):
  E15_ecosystems/key/**                      E15_ecosystems/key/
  E2_labelling/e15_*/G###/ (source excerpts) E2_labelling/e15_*/G*/
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import posixpath
import re
import runpy
import secrets
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                     # 08_experiments
E = ROOT / 'E2_labelling'
KEY = HERE / 'key'
E14 = ROOT / 'E14_blindall'
OUT = E / 'e15_blind'
BATCH = 14
PREFIX = 'G'
TASKS = {'write': ('TASK_WRITE_E14.md', 'TASK_WRITE.md'), 'match': ('TASK_MATCH.md', 'TASK_MATCH.md'), 'code': ('TASK_CODE.md', 'TASK_CODE.md')}
TASK_SHA256 = {  # E14 task files, frozen in e14_plan_freeze; copied verbatim
    'TASK_WRITE_E14.md': '395f3fd595acd067da0c8ec62cb0351df0a27809cbe034489f2b9cbd80a7a840',
    'TASK_MATCH.md': 'd98c70d6ffa9370ef9b90fbba14563bac3b18a8b75b8853bc8d36c1e2ab34d28',
    'TASK_CODE.md': 'a7d30b306b8ac7402d3b9327efbaf099cb7ea621e57f4cb3354850b704787817',
}
FORBIDDEN = re.compile(r'\b(?:fix|fixed|commit|later|changed|mined|repair|direction|E6|E7|E8|E9|E10|E11|E12|E13|E14|E15|T42|T43|T45|T46|T47|T48|T49|T50|WP7)\b', re.I)
KEY_EXTRA = ['ecosystem', 'framework', 'contract_mode', 'licence_at_parent', 'candidate_id']
PUBLIC_COLUMNS = ['item_id', 'repo', 'operation']
README = (b'# Source reading excerpts\n\nEach table row identifies one item: a repository and one API operation. The contract and '
          b'implementation directories preserve repository paths. Source files are complete except for privacy redactions; large '
          b'specification documents contain the selected operation and its local reference closure. Line positions in complete files '
          b'are retained. Excerpts have no VCS history. Read each row independently.\n')
TS_FILE = re.compile(r'\.(?:ts|mts|cts|js|mjs|cjs)$')
TS_HELPER = re.compile(r'\.(?:dto|schema|schemas|entity|model|models|pipe|guard|validator|validation|interceptor|filter|constants?|enum|enums|types?|interface|serializer|mapper)\.(?:ts|js)$|(?:^|/)(?:dto|dtos|schemas?|entities|models?|validators?|constants?|enums?|types)/[^/]+\.(?:ts|js)$|(?:^|/)(?:constants?|enums?|types|errors?)\.(?:ts|js)$', re.I)
PY_HELPER = re.compile(r'(?:^|/)(?:schemas?|models?|serializers?|validators?|dependencies|deps|constants?|enums?|exceptions?|errors?|permissions?|filters?|types)(?:\.py|/[^/]+\.py)$', re.I)


# ---------------------------------------------------------------- pure helpers (unit-tested)

def sha(data):
    return hashlib.sha256(data).hexdigest()


def cb(columns, rows):
    buf = io.StringIO(); w = csv.DictWriter(buf, columns, lineterminator='\n', extrasaction='ignore')
    w.writeheader(); w.writerows(rows)
    return buf.getvalue().encode()


def ts_comment_marker(data, path):
    """build.py writes '# [REDACTED attribution]' for every non-JVM/Go file; in TS/JS that line is not a comment."""
    if not TS_FILE.search(path):
        return data
    lines = data.decode().splitlines(keepends=True)
    fixed = ['// [REDACTED attribution]' + line[len('# [REDACTED attribution]'):] if line.startswith('# [REDACTED attribution]') else line for line in lines]
    out = ''.join(fixed).encode()
    assert len(out.decode().splitlines()) == len(data.decode().splitlines())
    return out


def import_targets(text, path, tree, eco):
    """Repository files imported by `path` that look like shared contract-adjacent helpers (DTOs, schemas, validators)."""
    out = set()
    if eco == 'ts':
        for spec in re.findall(r'''(?:from\s+|require\(\s*|import\(\s*)['"](\.{1,2}/[^'"]+)['"]''', text):
            base = posixpath.normpath(posixpath.join(posixpath.dirname(path), spec))
            for cand in (base, base + '.ts', base + '.js', base + '/index.ts', base + '/index.js'):
                if cand in tree and TS_HELPER.search(cand):
                    out.add(cand)
    else:
        for mod in re.findall(r'(?m)^\s*from\s+(\.*[\w.]*)\s+import\b', text) + re.findall(r'(?m)^\s*import\s+([\w.]+)', text):
            if mod.startswith('.'):
                dots = len(mod) - len(mod.lstrip('.'))
                anchor = posixpath.dirname(path)
                for _ in range(dots - 1):
                    anchor = posixpath.dirname(anchor)
                rel = mod.lstrip('.').replace('.', '/')
                bases = [posixpath.join(anchor, rel)] if rel else [anchor]
            else:
                rel = mod.replace('.', '/')
                bases = [p[:-len(rel + '.py')].rstrip('/') + '/' + rel if p.endswith('/' + rel + '.py') else rel for p in tree if p.endswith(rel + '.py')] or [rel]
            for base in bases:
                for cand in (base + '.py', base + '/__init__.py'):
                    cand = posixpath.normpath(cand)
                    if cand in tree and PY_HELPER.search(cand):
                        out.add(cand)
    return sorted(out - {path})


def helper_choice(required, manual, candidates, cap=8):
    selected = set(required) | set(manual)
    assert len(selected) <= cap, 'More than eight required implementation files'
    for path in sorted(set(candidates) - selected):
        if len(selected) < cap:
            selected.add(path)
    return selected, sorted(set(candidates) - selected)


def relabel(files, keys, mapping_from_prepare):
    """Rename build.py's Xnn ids to G### (same HMAC order) and strip the proposition from items.csv."""
    convert = {old: f'{PREFIX}{int(old[1:]):03}' for old in mapping_from_prepare}
    out = {}
    for path, data in files.items():
        if '/' in path:
            head, rest = path.split('/', 1)
            out[convert[head] + '/' + rest] = data
    new_keys = sorted((dict(k, item_id=convert[k['item_id']]) for k in keys), key=lambda k: k['item_id'])
    out['items.csv'] = cb(PUBLIC_COLUMNS, new_keys)
    out['README.md'] = README
    assert not FORBIDDEN.search(out['items.csv'].decode()), 'Forbidden word in items.csv'
    assert b'proposition' not in out['items.csv'].split(b'\n', 1)[0]
    return out, new_keys, convert


def batches(rows, size=BATCH):
    return [rows[k:k + size] for k in range(0, len(rows), size)]


def read_csv(path):
    csv.field_size_limit(sys.maxsize)
    with open(path, newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def copy_task(name, target):
    src = E14 / name
    assert sha(src.read_bytes()) == TASK_SHA256[name], 'E14 task file differs from its frozen bytes'
    shutil.copyfile(src, target)


def package_items(pkg):
    return read_csv(pkg / 'items.csv')


def write_packages(pkg, dest_root, items=None):
    items = items or package_items(pkg); made = []
    for n, b in enumerate(batches(items), 1):
        d = dest_root / f'e15_write_b{n}'
        if d.exists():
            raise SystemExit(f'refuse: {d} exists')
        d.mkdir(parents=True)
        for r in b:
            for sub in ('contract', 'impl'):
                if (pkg / r['item_id'] / sub).exists():
                    shutil.copytree(pkg / r['item_id'] / sub, d / r['item_id'] / sub)
        (d / 'items.csv').write_bytes(cb(PUBLIC_COLUMNS, b))
        copy_task(TASKS['write'][0], d / TASKS['write'][1])
        made.append(d)
    return made


def writer_props(dest_root, role):
    out = {}
    for b in sorted(dest_root.glob('e15_write_b*')):
        path = b / f'props_{role}.csv'
        if path.exists():
            out.update({r['item_id'].strip(): r for r in read_csv(path)})
    return out


def match_package(pkg, dest_root, miner, written):
    d = dest_root / 'e15_match'
    if d.exists():
        raise SystemExit('refuse: e15_match exists')
    items = package_items(pkg)
    missing = [r['item_id'] for r in items if r['item_id'] not in written]
    assert not missing, f'writer output missing for {len(missing)} items'
    d.mkdir(parents=True)
    rows = [dict(item_id=r['item_id'], operation=r['operation'], proposition_A=miner[r['item_id']], proposition_B=written[r['item_id']]['proposition'])
            for r in items]
    (d / 'pairs.csv').write_bytes(cb(['item_id', 'operation', 'proposition_A', 'proposition_B'], rows))
    copy_task(TASKS['match'][0], d / TASKS['match'][1])
    return d


def code_packages(pkg, dest_root, written, prefix='e15_code_b'):
    items = [dict(r, proposition=written[r['item_id']]['proposition']) for r in package_items(pkg)
             if written[r['item_id']]['proposition'].strip().upper() not in ('NONE', '')]
    made = []
    for n, b in enumerate(batches(items), 1):
        d = dest_root / f'{prefix}{n}'
        if d.exists():
            raise SystemExit(f'refuse: {d} exists')
        d.mkdir(parents=True)
        for r in b:
            for sub in ('contract', 'impl'):
                if (pkg / r['item_id'] / sub).exists():
                    shutil.copytree(pkg / r['item_id'] / sub, d / r['item_id'] / sub)
        (d / 'items.csv').write_bytes(cb(PUBLIC_COLUMNS + ['proposition'], b))
        copy_task(TASKS['code'][0], d / TASKS['code'][1])
        made.append(d)
    return made


# ---------------------------------------------------------------- items stage (needs local clones; supervisor only)

def base_builder():
    """E7_mining/build.py with E15 adapters. Importing it loads E7 mine.py, which lists local upstream folders."""
    B = runpy.run_path(str(ROOT / 'E7_mining/build.py'))
    MINE = runpy.run_path(str(HERE / 'mine_e15.py'))
    original_sanitize = B['prepare'].__globals__['sanitize']
    original_project_yaml = B['project_yaml']

    def sanitize(raw, path, needles):
        return ts_comment_marker(original_sanitize(raw, path, needles), path)

    def helper_selection(git, parent, required, manual=()):
        tree = git.tree(parent); candidates = []
        for path in sorted(required):
            eco = 'py' if path.endswith('.py') else 'ts' if TS_FILE.search(path) else None
            if eco and path in tree:
                text = git.blobs([tree[path]])[tree[path].oid].decode('utf-8', 'replace')
                candidates += [p for p in import_targets(text, path, tree, eco) if not MINE['excluded'](p)]
        assert set(required) | set(manual) <= tree.keys(), 'Missing implementation evidence'
        return helper_choice(required, manual, candidates)

    def project_yaml(raw, path, operation, fragments=()):
        # build_t50.py adapter: a generated document may expand a mount prefix into every paths key.
        if not fragments:
            method, target = operation.split(' ', 1)
            _, nodes = B['yaml_nodes'](raw.decode())
            direct = [p for p in nodes if len(p) == 3 and p[0] == 'paths' and p[2] == method.lower() and (target == p[1] or target.endswith(p[1]))]
            if not direct:
                mounted = [p for p in nodes if len(p) == 3 and p[0] == 'paths' and p[2] == method.lower() and p[1].endswith(target)]
                B['require'](len(mounted) == 1, 'Cannot identify unique mounted operation')
                operation = method + ' ' + mounted[0][1]
        return original_project_yaml(raw, path, operation, fragments)

    original_project_json = B['project_json']

    def project_json(raw, path, operation, fragments=()):
        # ED7 (2026-12-05): build.py matches `target == p or target.endswith(p)`, so a shorter key such as '/jobs'
        # also matches '/queues/{name}/jobs'. When the operation's path is an exact key, select exactly that key
        # (same pointers the default branch copies); otherwise the original behaviour is unchanged.
        if not fragments:
            method, target = operation.split(' ', 1)
            paths = json.loads(raw).get('paths', {})
            if target in paths:
                esc = target.replace('~', '~0').replace('/', '~1')
                fragments = (f'/paths/{esc}/{method.lower()}',) + ((f'/paths/{esc}/parameters',) if 'parameters' in paths[target] else ())
        return original_project_json(raw, path, operation, fragments)

    g = B['prepare'].__globals__
    g['sanitize'] = sanitize; g['helper_selection'] = helper_selection
    B['contract_files'].__globals__['project_yaml'] = project_yaml
    B['contract_files'].__globals__['project_json'] = project_json
    return B, MINE


def accepted_items():
    rows = [json.loads(p.read_text()) for p in sorted((KEY / 'e15_items').glob('*.json'))]
    assert rows and all(r['source_task'] == 'E15' and r['set'] == 'new' for r in rows)
    assert all(r.get('licence_at_parent') not in (None, '', 'UNKNOWN', 'RESTRICTIVE') for r in rows)
    return rows


def build_items(salt):
    B, MINE = base_builder()
    rows = accepted_items()
    repos = {r['repo']: MINE['UPSTREAM'] / (r['repo'] + '.git') for r in rows}
    fixtures = sorted(B['O']['AUTH'].glob('*.yaml')); needles = B['O']['fixture_needles'](fixtures)
    files, _, log, keys = B['prepare'](rows, repos, salt, needles)
    out, new_keys, convert = relabel(files, keys, [k['item_id'] for k in keys])
    for d in log['items']:
        d['item_id'] = convert[d['item_id']]
    for p in log['cross_item_pairs']:
        p['earlier'] = convert[p['earlier']]; p['later'] = convert[p['later']]
    log['package_hashes'] = {p: sha(d) for p, d in sorted(out.items())}
    log['assertions'].update(no_proposition_in_package=True, ts_comment_markers=True)
    for data in out.values():
        B['require'](not B['O']['privacy_findings'](data, needles), 'Private value detected (suppressed)')
    key_columns = B['KEY_COLUMNS'] + KEY_EXTRA
    return out, cb(key_columns, new_keys), log, new_keys


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--stage', required=True, choices=('items', 'verify', 'write', 'match', 'code', 'recode')); a = ap.parse_args()
    if a.stage in ('items', 'verify'):
        salt_path = KEY / 'e15_shuffle_salt.txt'
        if a.stage == 'items':
            for p in (OUT, KEY / 'e15_key.csv', KEY / 'e15_accepted_full.json', KEY / 'e15_build_log.json'):
                if p.exists():
                    raise SystemExit(f'refuse: {p} exists')
            if not salt_path.exists():
                with salt_path.open('x') as f:
                    f.write(secrets.token_hex(32) + '\n')
        salt = salt_path.read_text().strip()
        files, key_bytes, log, keys = build_items(salt)
        if a.stage == 'verify':
            actual = {p.relative_to(OUT).as_posix(): p.read_bytes() for p in OUT.rglob('*') if p.is_file()}
            assert actual == files, 'Package differs from deterministic rebuild'
            assert (KEY / 'e15_key.csv').read_bytes() == key_bytes
            print(json.dumps(dict(verified=True, **log['summary']))); return
        OUT.mkdir(parents=True)
        for rel, data in sorted(files.items()):
            p = OUT / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
        with (KEY / 'e15_key.csv').open('xb') as f:
            f.write(key_bytes)
        with (KEY / 'e15_accepted_full.json').open('x') as f:
            json.dump(keys, f, ensure_ascii=False, indent=2); f.write('\n')
        with (KEY / 'e15_build_log.json').open('x') as f:
            json.dump(log, f, ensure_ascii=False, indent=2, sort_keys=True); f.write('\n')
        print(json.dumps(log['summary']))
    elif a.stage == 'write':
        print('write packages', len(write_packages(OUT, E)))
    elif a.stage == 'match':
        miner = {r['item_id']: r['proposition'] for r in json.loads((KEY / 'e15_accepted_full.json').read_text())}
        match_package(OUT, E, miner, writer_props(E, 'W4')); print('match package written')
    elif a.stage == 'code':
        print('code packages', len(code_packages(OUT, E, writer_props(E, 'W4'))))
    else:
        print('recode packages', len(code_packages(OUT, E, writer_props(E, 'W4'), prefix='e15_recode_b')))


if __name__ == '__main__':
    main()
