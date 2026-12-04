#!/usr/bin/python3
"""E15 (journal WP7): mechanical, seeded repository selection for TypeScript and Python REST services.

Adapted from E7_mining/t50_repo_selection (SELECTION.md, check.sh). Differences from T50, all
mechanical: the name/topic screen is a fixed token rule (T50 read names by hand), the server
framework is detected from HEAD manifests, OpenAPI files are content-verified (T50 counted
file names only), and the final choice among qualifying repositories is a seeded HMAC order
capped at N per ecosystem (T50 took every qualifying repository).

Only `search` and `check` contact the network, through the authenticated `gh api` CLI wrapped by Gh: every raw
response is cached under selection/raw/ (git-ignored: it holds upstream file bytes), calls are paced below the
search (30/min) and core (5,000/h) limits, and failures back off and retry. A crashed run is resumed by rerunning
the same command: cached responses are replayed and only missing calls reach GitHub.
    select_repos.py search --eco ts            -> selection/raw/search_ts.jsonl
    select_repos.py screen --eco ts            -> selection/seed_ts.tsv, selection/screened_out_ts.tsv
    select_repos.py check  --eco ts            -> selection/meta_ts.tsv
    select_repos.py select --eco ts            -> selection/selected_ts.tsv, selection/excluded_ts.tsv
"""
import argparse
import base64
import csv
import hashlib
import hmac
import io
import json
from pathlib import Path
import re
import runpy
import subprocess
import time
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
OUT = HERE / 'selection'
RAW = OUT / 'raw'
MINE = runpy.run_path(str(HERE / 'mine_e15.py'))
SEARCH_INTERVAL = 2.2      # seconds between search calls: < 30 per minute
CORE_INTERVAL = 0.8        # seconds between core calls: < 4,500 per hour
BACKOFF = (15, 60, 120, 300, 600)   # seconds; rate-limit and transient failures

N_MAX = 25                 # ⚠️ per ecosystem; chosen so that a per-repo cap of 10 cannot bind the 50-item target
MIN_STARS = 50
MIN_COMMITS = 300
MAX_SIZE_KB = 1024 * 1024  # 1 GB, as T50
PUSHED_SINCE = '2026-01-01'
CREATED_BEFORE = '2025-01-01'
MAX_SPEC_FETCH = 5
MAX_MANIFEST_FETCH = 10

ECO = {
    'ts': dict(language='TypeScript', topics=['nestjs', 'express', 'openapi', 'openapi3', 'swagger', 'rest-api']),
    'py': dict(language='Python', topics=['fastapi', 'connexion', 'django-rest-framework', 'drf', 'flask', 'openapi', 'openapi3', 'swagger', 'rest-api']),
}
OSI_SPDX = {'Apache-2.0', 'MIT', 'BSD-2-Clause', 'BSD-3-Clause', 'ISC', 'MPL-2.0', 'LGPL-2.1', 'LGPL-3.0', 'GPL-2.0', 'GPL-3.0',
            'AGPL-3.0', 'EPL-1.0', 'EPL-2.0', '0BSD', 'Unlicense', 'Zlib', 'BSL-1.0', 'Artistic-2.0', 'EUPL-1.2', 'UPL-1.0', 'MS-PL'}
UNDECIDED_SPDX = {'NOASSERTION', 'OTHER'}
# Fixed token rule replacing T50's manual reading of names and topics.
EXCLUDE_TOKENS = set('''awesome boilerplate boilerplates starter starters template templates example examples sample samples demo demos
tutorial tutorials course courses learn learning workshop bootcamp playground sandbox practice exercise exercises toy skeleton
scaffold scaffolding seed cookiecutter sdk client clients lib library libraries plugin plugins extension extensions cli generator
generators codegen framework frameworks toolkit kit cheatsheet interview homework assignment study realworld'''.split())
SPEC_NAME = re.compile(r'(^|/)[^/]*(openapi|swagger)[^/]*\.(ya?ml|json)$|(^|/)(openapi|swagger)/[^/]*\.(ya?ml|json)$', re.I)
SPEC_EXCLUDE = re.compile(r'(^|/)(test|tests|testdata|example|examples|sample|samples|fixture|fixtures|vendor|node_modules|third_party|e2e|mock|mocks)(/|$)', re.I)
PY_MANIFEST = re.compile(r'(^|/)(requirements[^/]*\.(txt|in)|pyproject\.toml|setup\.py|setup\.cfg|Pipfile)$')
TS_MANIFEST = re.compile(r'(^|/)package\.json$')
TS_FRAMEWORKS = (('nestjs', ('@nestjs/core',)), ('express', ('express',)))
TS_CONTRACT_TOOLS = ('@nestjs/swagger', 'swagger-jsdoc', 'swagger-ui-express', 'express-openapi-validator', 'tsoa', 'openapi-backend', 'express-openapi')
PY_PACKAGES = ('connexion', 'fastapi', 'djangorestframework', 'drf-spectacular', 'drf-yasg', 'flask', 'flask-smorest', 'flask-restx', 'flasgger', 'apispec')
PY_FLASK_DOC = ('flask-smorest', 'flask-restx', 'flasgger', 'apispec', 'connexion')
META_COLUMNS = ['ecosystem', 'repo', 'clone_name', 'stars', 'language', 'licence_spdx', 'licence_head', 'archived', 'fork', 'size_kb',
                'default_branch', 'created', 'pushed', 'commits', 'tree_truncated', 'spec_candidates', 'spec_verified', 'spec_example',
                'framework', 'contract_tools', 'error']


class NotFound(RuntimeError):
    pass


class Gh:
    """The only network entry point: `gh api ARGS` with an on-disk cache, pacing and backoff.
    runner/sleep/clock are injectable so the tests never start a process or wait."""

    def __init__(self, cache=RAW / 'gh', runner=None, sleep=time.sleep, clock=time.monotonic):
        self.cache = Path(cache); self.runner = runner or self._run; self.sleep = sleep; self.clock = clock
        self.last = {'search': -1e9, 'core': -1e9}; self.network_calls = 0

    @staticmethod
    def _run(argv):
        return subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def _paths(self, args):
        key = hashlib.sha256(json.dumps(list(args)).encode()).hexdigest()
        folder = self.cache / key[:2]
        return folder / (key + '.out'), folder / (key + '.404'), key

    def __call__(self, *args):
        out, missing, key = self._paths(args)
        if out.exists():
            return out.read_bytes()
        if missing.exists():
            raise NotFound(' '.join(args))
        kind = 'search' if any(a.startswith('search/') for a in args) else 'core'
        interval = SEARCH_INTERVAL if kind == 'search' else CORE_INTERVAL
        for attempt in range(len(BACKOFF) + 1):
            wait = self.last[kind] + interval - self.clock()
            if wait > 0:
                self.sleep(wait)
            self.last[kind] = self.clock(); self.network_calls += 1
            r = self.runner(['gh', 'api', *args])
            if r.returncode == 0:
                self._store(out, key, args, r.stdout)
                return r.stdout
            err = (r.stderr or b'').decode('utf-8', 'replace')
            if re.search(r'HTTP 404|Not Found', err):
                self._store(missing, key, args, b'')
                raise NotFound(' '.join(args))
            if attempt < len(BACKOFF):
                self.sleep(BACKOFF[attempt])   # 403/429 rate limit, 5xx, network: wait and retry
        raise RuntimeError('gh api failed after retries: ' + ' '.join(a for a in args if not a.startswith('-')))

    def _store(self, path, key, args, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix('.tmp'); tmp.write_bytes(data); tmp.replace(path)   # never a half-written cache file
        with (self.cache / 'index.jsonl').open('a') as f:
            f.write(json.dumps(dict(key=key, args=list(args), status='404' if path.suffix == '.404' else 'ok', bytes=len(data))) + '\n')


def gh(*args):
    """Default network entry point (created lazily so importing this module never touches the cache)."""
    global _GH
    try:
        _GH
    except NameError:
        _GH = Gh()
    return _GH(*args)


def queries(eco):
    e = ECO[eco]
    return [f'topic:{t} language:{e["language"]} stars:>={MIN_STARS} pushed:>={PUSHED_SINCE} created:<{CREATED_BEFORE} archived:false fork:false'
            for t in e['topics']]


def search(eco, call=gh):
    seen = {}
    for q in queries(eco):
        for page in range(1, 11):
            data = json.loads(call('-X', 'GET', 'search/repositories', '-f', 'q=' + q, '-f', 'per_page=100', '-f', f'page={page}',
                                   '-f', 'sort=updated', '-f', 'order=desc'))
            for it in data.get('items', []):
                seen.setdefault(it['full_name'], dict(
                    repo=it['full_name'], stars=it['stargazers_count'], language=it.get('language') or '',
                    licence_spdx=(it.get('license') or {}).get('spdx_id') or 'NONE', archived=it['archived'], fork=it['fork'],
                    size_kb=it['size'], default_branch=it['default_branch'], created=it['created_at'][:10], pushed=it['pushed_at'][:10],
                    topics=sorted(it.get('topics') or []), query=q))
            if len(data.get('items', [])) < 100:
                break
    return [seen[k] for k in sorted(seen, key=str.casefold)]


def tokens(text):
    return {t for t in re.split(r'[^a-z0-9]+', text.casefold()) if t}


def name_screen(row):
    """Return the excluding tokens of the repository name and topics (empty set: kept)."""
    words = tokens(row['repo'].split('/', 1)[1])
    for topic in row.get('topics', []):
        words |= tokens(topic)
    return sorted(words & EXCLUDE_TOKENS)


def screen(rows, eco, prior):
    keep, out = [], []
    for r in rows:
        reasons = []
        if is_prior(r['repo'], prior):
            reasons.append('PRIOR_STUDY_REPOSITORY')
        hit = name_screen(r)
        if hit:
            reasons.append('NAME_TOPIC:' + '+'.join(hit))
        if r['language'] != ECO[eco]['language']:
            reasons.append('LANGUAGE:' + (r['language'] or 'none'))
        if r['archived'] or r['fork']:
            reasons.append('ARCHIVED_OR_FORK')
        if int(r['size_kb']) > MAX_SIZE_KB:
            reasons.append('SIZE')
        if int(r['stars']) < MIN_STARS:
            reasons.append('STARS')
        if r['licence_spdx'] not in OSI_SPDX | UNDECIDED_SPDX:
            reasons.append('LICENCE:' + r['licence_spdx'])
        (out if reasons else keep).append(dict(r, reasons=';'.join(reasons)))
    return keep, out


def licence_class(text):
    """Verbatim from E7_mining/review_t50.py (T50 parent licence gate)."""
    lowered = text.casefold()
    if re.search(r'business source licen[cs]e|server side public licen[cs]e|commons clause|elastic licen[cs]e|(?:for|only|limited to) non.commercial (?:use|purposes)|non.commercial (?:use )?only|not for commercial|commercial use (?:is prohibited|requires)|source.available licen[cs]e|functional source licen[cs]e|sustainable use licen[cs]e', lowered): return 'RESTRICTIVE'
    if 'gnu affero general public license' in lowered: return 'AGPL-3.0'
    if 'gnu lesser general public license' in lowered: return 'LGPL'
    if 'gnu general public license' in lowered: return 'GPL'
    if 'mozilla public license' in lowered: return 'MPL-2.0'
    if 'eclipse public license' in lowered: return 'EPL'
    if 'apache license' in lowered and '2.0' in lowered: return 'Apache-2.0'
    if 'permission is hereby granted, free of charge' in lowered: return 'MIT'
    if 'redistribution and use in source and binary forms' in lowered: return 'BSD'
    if 'permission to use, copy, modify, and/or distribute' in lowered: return 'ISC'
    return 'UNKNOWN'


def ts_framework(manifests):
    deps, all_deps = set(), set()
    for raw in manifests:
        try:
            value = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(value, dict):
            continue
        deps |= set((value.get('dependencies') or {}).keys())
        for k in ('dependencies', 'devDependencies', 'peerDependencies'):
            all_deps |= set((value.get(k) or {}).keys())
    framework = next((name for name, markers in TS_FRAMEWORKS if any(m in deps for m in markers)), '')
    return framework, sorted(t for t in TS_CONTRACT_TOOLS if t in all_deps)


def py_packages(text):
    found = set()
    for name in PY_PACKAGES:
        spelled = re.escape(name).replace(r'\-', '[-_]')
        if re.search(r'(?im)(?:^|["\'\s,\[(])' + spelled + r'(?![\w.-])', text):
            found.add(name)
    return found


def py_framework(manifests):
    found = set()
    for raw in manifests:
        found |= py_packages(raw.decode('utf-8', 'replace') if isinstance(raw, bytes) else raw)
    if 'connexion' in found:
        framework = 'connexion'
    elif 'fastapi' in found:
        framework = 'fastapi'
    elif 'djangorestframework' in found:
        framework = 'drf'
    elif 'flask' in found and found & set(PY_FLASK_DOC):
        framework = 'flask-openapi'
    else:
        framework = ''
    return framework, sorted(found - {'flask'})


def depth_order(paths):
    return sorted(paths, key=lambda p: (p.count('/'), p))


def raw_file(call, repo, path, ref):
    return call('-H', 'Accept: application/vnd.github.raw', f'repos/{repo}/contents/{quote(path)}?ref={quote(ref, safe="")}')


def check(row, eco, call=gh):
    """Metadata, HEAD tree and HEAD manifest/contract files only; no commit content is read."""
    repo = row['repo']; out = {c: '' for c in META_COLUMNS}
    out.update(ecosystem=eco, repo=repo, clone_name=repo.replace('/', '__'))
    try:
        m = json.loads(call(f'repos/{repo}'))
        out.update(stars=m['stargazers_count'], language=m.get('language') or '', licence_spdx=(m.get('license') or {}).get('spdx_id') or 'NONE',
                   archived=m['archived'], fork=m['fork'], size_kb=m['size'], default_branch=m['default_branch'],
                   created=m['created_at'][:10], pushed=m['pushed_at'][:10])
        br = m['default_branch']
        tree = json.loads(call(f'repos/{repo}/git/trees/{br}?recursive=1'))
        out['tree_truncated'] = bool(tree.get('truncated'))
        paths = [t['path'] for t in tree.get('tree', []) if t.get('type') == 'blob']
        specs = depth_order(p for p in paths if SPEC_NAME.search(p) and not SPEC_EXCLUDE.search(p) and not MINE['excluded'](p))
        out['spec_candidates'] = len(specs)
        verified = []
        for p in specs[:MAX_SPEC_FETCH]:
            try:
                if MINE['openapi'](raw_file(call, repo, p, br)):
                    verified.append(p)
            except NotFound:
                pass
        out['spec_verified'] = len(verified); out['spec_example'] = verified[0] if verified else ''
        if not verified:
            return out  # criterion 1 fails; no further calls
        pattern = TS_MANIFEST if eco == 'ts' else PY_MANIFEST
        manifests = [p for p in depth_order(paths) if pattern.search(p) and p.count('/') <= 3 and not MINE['excluded'](p)][:MAX_MANIFEST_FETCH]
        contents = []
        for p in manifests:
            try:
                contents.append(raw_file(call, repo, p, br))
            except NotFound:
                pass
        framework, tools = (ts_framework if eco == 'ts' else py_framework)(contents)
        out.update(framework=framework, contract_tools='+'.join(tools))
        head = call('-i', f'repos/{repo}/commits?per_page=1&sha={br}').decode('utf-8', 'replace')
        last = re.search(r'(?im)^link:.*[?&]page=(\d+)>; rel="last"', head)
        out['commits'] = int(last.group(1)) if last else 1
        if out['licence_spdx'] in OSI_SPDX:
            out['licence_head'] = out['licence_spdx']
        else:
            try:
                lic = json.loads(call(f'repos/{repo}/license'))
                out['licence_head'] = licence_class(base64.b64decode(lic.get('content', '')).decode('utf-8', 'replace'))
            except NotFound:
                out['licence_head'] = 'UNKNOWN'   # no licence file GitHub can detect: fails C6
    except (RuntimeError, ValueError, KeyError) as error:
        out['error'] = type(error).__name__
    return out


def criteria(m, eco):
    """Return the failed criteria for one meta row (empty list: qualifies)."""
    failed = []
    if m.get('error'):
        failed.append('ERROR')
        return failed
    if not int(m['spec_verified'] or 0):
        failed.append('C1_NO_VERIFIED_OPENAPI_AT_HEAD')
        return failed
    if m['language'] != ECO[eco]['language']:
        failed.append('C2_LANGUAGE')
    if int(m['commits'] or 0) < MIN_COMMITS:
        failed.append('C3_COMMITS')
    if int(m['size_kb']) > MAX_SIZE_KB:
        failed.append('C4_SIZE')
    if str(m['archived']) == 'True' or str(m['fork']) == 'True':
        failed.append('C5_ARCHIVED_OR_FORK')
    if m['licence_head'] in {'', 'UNKNOWN', 'RESTRICTIVE'}:
        failed.append('C6_LICENCE')
    if not m['framework']:
        failed.append('C7_NO_SERVER_FRAMEWORK')
    return failed


def order_key(seed, repo):
    return hmac.new(seed.encode(), repo.casefold().encode(), hashlib.sha256).hexdigest()


def select(meta_rows, eco, seed, n=N_MAX):
    qualifying, excluded = [], []
    for m in meta_rows:
        failed = criteria(m, eco)
        (excluded if failed else qualifying).append(dict(m, reasons=';'.join(failed)))
    qualifying.sort(key=lambda m: order_key(seed, m['repo']))
    chosen = qualifying[:n]
    for m in qualifying[n:]:
        excluded.append(dict(m, reasons='NOT_DRAWN_BEYOND_N_MAX'))
    chosen = [dict(m, hmac_rank=i) for i, m in enumerate(chosen, 1)]
    return chosen, sorted(excluded, key=lambda m: m['repo'].casefold())


def write_tsv(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO(); w = csv.DictWriter(buf, columns, delimiter='\t', lineterminator='\n', extrasaction='ignore')
    w.writeheader(); w.writerows(rows)
    with path.open('x') as f:
        f.write(buf.getvalue())


def read_tsv(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter='\t'))


def prior_repositories(path):
    """prior_repos.txt (supervisor): '# comment' lines, then `clone_name<TAB>owner/name` (owner/name if known).
    Returns lower-case owner/name strings, plus bare clone names for lines without owner/name."""
    assert path.exists(), 'prior_repos.txt is required (supervisor-written)'
    names = set()
    for line in path.read_text().splitlines():
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        fields = line.split()
        full = [f for f in fields if '/' in f]
        names |= {f.casefold() for f in full} if full else {fields[0].casefold()}
    return names


def is_prior(repo, prior):
    return repo.casefold() in prior or repo.split('/', 1)[1].casefold() in {p for p in prior if '/' not in p}


SELECTED_COLUMNS = ['repo', 'clone_name', 'stars', 'language', 'licence_head', 'framework', 'contract_tools', 'spec_example', 'hmac_rank']
SEARCH_COLUMNS = ['repo', 'stars', 'language', 'licence_spdx', 'archived', 'fork', 'size_kb', 'default_branch', 'created', 'pushed', 'topics', 'query', 'reasons']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['search', 'screen', 'check', 'select'])
    ap.add_argument('--eco', required=True, choices=sorted(ECO))
    a = ap.parse_args(); eco = a.eco
    if a.action == 'search':
        target = RAW / f'search_{eco}.jsonl'
        assert not target.exists(), 'Refusing to replace search output'
        rows = search(eco)
        RAW.mkdir(parents=True, exist_ok=True)
        with target.open('x') as f:
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + '\n')
        print(json.dumps(dict(ecosystem=eco, repositories=len(rows), queries=len(queries(eco)))))
    elif a.action == 'screen':
        rows = [json.loads(line) for line in (RAW / f'search_{eco}.jsonl').read_text().splitlines()]
        keep, out = screen(rows, eco, prior_repositories(HERE / 'prior_repos.txt'))
        fmt = lambda rs: [dict(r, topics=','.join(r['topics'])) for r in rs]
        write_tsv(OUT / f'seed_{eco}.tsv', SEARCH_COLUMNS, fmt(keep)); write_tsv(OUT / f'screened_out_{eco}.tsv', SEARCH_COLUMNS, fmt(out))
        print(json.dumps(dict(ecosystem=eco, kept=len(keep), screened_out=len(out))))
    elif a.action == 'check':
        target = OUT / f'meta_{eco}.tsv'
        assert not target.exists(), 'Refusing to replace metadata output'
        rows = read_tsv(OUT / f'seed_{eco}.tsv'); metas = []
        for r in rows:
            metas.append(check(r, eco)); print(json.dumps({k: metas[-1][k] for k in ('repo', 'spec_verified', 'framework', 'error')}), flush=True)
        # One more pass for errors (Gh already retried each call with backoff); a persistent error excludes the repository.
        metas = [check(r, eco) if m['error'] else m for r, m in zip(rows, metas)]
        write_tsv(target, META_COLUMNS, metas)
        print(json.dumps(dict(ecosystem=eco, checked=len(metas), errors=sum(bool(m['error']) for m in metas))))
    else:
        seed = (HERE / 'seed_e15.txt').read_text().strip()
        assert re.fullmatch(r'[0-9a-f]{64}', seed), 'seed_e15.txt must hold the 64-hex seed'
        chosen, excluded = select(read_tsv(OUT / f'meta_{eco}.tsv'), eco, seed)
        write_tsv(OUT / f'selected_{eco}.tsv', SELECTED_COLUMNS, chosen)
        write_tsv(OUT / f'excluded_{eco}.tsv', ['repo', 'reasons'], excluded)
        print(json.dumps(dict(ecosystem=eco, selected=len(chosen), excluded=len(excluded))))


if __name__ == '__main__':
    main()
