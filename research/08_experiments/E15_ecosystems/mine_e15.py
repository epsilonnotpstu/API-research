#!/usr/bin/python3
"""E15 (journal WP7): frozen, content-verified candidate pool for TypeScript and Python services.

Adapted from E7_mining/mine.py, mine2.py and mine3.py (T50). Read-only Git on local bare
clones; upstream bytes are data and are never executed. No network access.

Run (miner chat P07, after the selection freeze F1):
    /usr/bin/python3 -I -B 08_experiments/E15_ecosystems/mine_e15.py pool
    /usr/bin/python3 -I -B 08_experiments/E15_ecosystems/mine_e15.py nocue-sample
"""
import argparse
from collections import Counter
import csv
import hashlib
import hmac
import json
import os
from pathlib import Path
import posixpath
import re
import subprocess

HERE = Path(__file__).resolve().parent
KEY = HERE / 'key'
SELECTION_DIR = HERE / 'selection'
# Clone location fixed by the supervisor (NTFS drive; the path contains a space). Bare clones only, so no
# upstream file names are materialised on NTFS. E15_UPSTREAM may override it, e.g. for a copy on another disk.
UPSTREAM = Path(os.environ.get('E15_UPSTREAM', '/run/media/afridi/Shared Data/api_research_upstream_e15'))
ECOSYSTEMS = ('ts', 'py')
NOCUE_PER_ECOSYSTEM = 60

# ---------------------------------------------------------------------------
# Copied verbatim from E7_mining/mine.py (CUE, STRONG, MEDIUM, OP) and mine2.py
# (SKIP_MESSAGE, EXCLUDE, DOCS, BEHAVIOUR). test_e15.py checks the patterns are identical.
CUE = re.compile(r'\b(?:fix(?:es|ed|ing)?|correct\w*|align\w*|match\w*|mismatch\w*|wrong|missing|incorrect\w*|inconsisten\w*|conform\w*|according to (?:the )?(?:spec|docs)|bug\w*)\b', re.I)
STRONG = re.compile(r'\b(?:mismatch\w*|incorrect\w*|inconsisten\w*|wrong|align\w*|conform\w*|according to (?:the )?(?:spec|docs))\b', re.I)
MEDIUM = re.compile(r'\b(?:fix(?:es|ed|ing)?|correct\w*|bug\w*)\b', re.I)
OP = re.compile(r'controller|resource|handler|endpoint|route|validator|serializ|exception|dto|model|openapi|swagger|api.?spec|api.?doc|(?:^|/)api/', re.I)
SKIP_MESSAGE = re.compile(r'^(?:revert|release|bump|merge|chore\(deps\)|build\(deps\))\b|dependabot|renovate|\b(?:reformat|formatting|spotless)\b', re.I)
EXCLUDE = re.compile(r'(?:^|/)(?:\.github|\.circleci|ci|helm|charts?|k8s|kubernetes|docker|compose|deploy(?:ment)?s?|terraform|tests?|testing|testfixtures|fixtures?|generated|target|vendor|node_modules|examples?|samples?|benchmarks?|sdks?|clients?|client-go|httpclient(?:-next)?|[^/]*-sdk|[^/]*-examples)(?:/|$)|src/(?:test|it)/|_test\.go$|\.test\.|\.spec\.', re.I)
DOCS = re.compile(r'(?:^|/)(?:docs?|documentation|website|site)(?:/|$)', re.I)
BEHAVIOUR = re.compile(r'controller|resource|handler|endpoint|route|validator|serializ|exception|dto|model|mapper|(?:^|/)(?:api|rest|web|http)(?:/|$)', re.I)
# ---------------------------------------------------------------------------

DATA = re.compile(r'\.(?:ya?ml|json)$', re.I)
# E15 additions. Test, build, front-end and tooling paths of the two ecosystems.
EXCLUDE_E15 = re.compile(
    r'(?:^|/)(?:__tests__|__mocks__|e2e|cypress|playwright|coverage|dist|build|\.next|\.nuxt|\.venv|venv|'
    r'site-packages|migrations|alembic|typings|stubs|locales?|i18n|frontend|front-end|webui|web-ui|ui|storybook|\.storybook|'
    r'apps/(?:web|frontend|admin|ui|dashboard|docs))(?:/|$)'
    r'|(?:^|/)(?:test_[^/]*|[^/]*_test|conftest)\.py$|\.d\.ts$|\.(?:min|bundle)\.js$', re.I)
# Data files that can never be an OpenAPI root; skipping them only saves reads.
NOT_CONTRACT_DATA = re.compile(
    r'(?:^|/)(?:package(?:-lock)?\.json|tsconfig[^/]*\.json|jsconfig\.json|\.eslintrc[^/]*|\.prettierrc[^/]*|'
    r'pnpm-lock\.yaml|pnpm-workspace\.yaml|lerna\.json|nx\.json|turbo\.json|nest-cli\.json|angular\.json|'
    r'renovate\.json|\.?babelrc[^/]*|(?:docker-)?compose[^/]*\.ya?ml|mkdocs\.ya?ml|\.pre-commit-config\.yaml|'
    r'codecov\.ya?ml|\.readthedocs\.ya?ml|\.gitlab-ci\.yml)$', re.I)
CODE = {'ts': re.compile(r'(?<!\.d)\.(?:ts|mts|cts|js|mjs|cjs)$', re.I), 'py': re.compile(r'\.py$', re.I)}
NON_PRODUCTION = re.compile(
    r'(?:^|/)(?:scripts?|tools?|bin|hack|cli|seeds?|seeders?|benchmarks?|testdata|sandbox|playground|codegen)(?:/|$)'
    r'|(?:^|/)(?:jest|vite|vitest|webpack|rollup|babel|eslint|prettier|commitlint|tailwind|postcss|karma|gulpfile|gruntfile)[^/]*\.[cm]?[jt]s$'
    r'|(?:^|/)(?:setup|noxfile|tasks|fabfile|manage|conftest)\.py$', re.I)
ECO_BEHAVIOUR = {
    'ts': re.compile(r'resolver|router|routes?|middleware|guard|pipe|interceptor|filter|schema|entity|validation|service|error|(?:^|/)(?:server|app)(?:/|$)', re.I),
    'py': re.compile(r'views?|viewsets?|routers?|routes?|endpoints?|schemas?|serializers?|validators?|dependencies|deps|errors?|resources?|crud|services?|apis?|(?:^|/)app(?:/|$)', re.I),
}
# Contract layer expressed in code (analogue of JVM springdoc/swagger annotations and Go swag comments).
TS_IMPORT_NEST = re.compile(r'''from\s+['"]@nestjs/swagger['"]''')
TS_USE_NEST = re.compile(r'@Api[A-Z]\w*\s*\(')
TS_IMPORT_TSOA = re.compile(r'''from\s+['"]tsoa['"]''')
TS_USE_TSOA = re.compile(r'@(?:Route|Response|SuccessResponse|Example|Produces|Tags|OperationId)\s*\(')
JSDOC_OPENAPI = re.compile(r'(?m)^\s*\*\s*@(?:openapi|swagger)\b')
PY_IMPORT_FASTAPI = re.compile(r'(?m)^\s*(?:from\s+fastapi\b|import\s+fastapi\b)')
PY_FASTAPI_DOC = re.compile(r'@\w+(?:\.\w+)*\.(?:get|post|put|patch|delete|head|options|api_route)\((?:[^()]|\([^()]*\))*?\b(?:responses|response_model|response_description|summary|openapi_extra|deprecated|status_code)\s*=', re.S)
PY_IMPORT_DRF = re.compile(r'(?m)^\s*(?:from|import)\s+(?:drf_spectacular|drf_yasg)\b')
PY_USE_DRF = re.compile(r'\b(?:extend_schema|extend_schema_view|extend_schema_field|extend_schema_serializer|swagger_auto_schema|OpenApiParameter|OpenApiResponse)\b')
PY_IMPORT_FLASK = re.compile(r'(?m)^\s*(?:from|import)\s+(?:flask_smorest|flask_restx|flask_restplus|flasgger|apispec)\b')
PY_USE_FLASK = re.compile(r'@\w+\.(?:doc|response|arguments|expect|marshal_with|alt_response)\s*\(|\bswag_from\s*\(')


def excluded(path):
    return bool(EXCLUDE.search(path) or EXCLUDE_E15.search(path))


def data_path(path):
    return bool(DATA.search(path)) and not NOT_CONTRACT_DATA.search(path) and not excluded(path)


def production(path, eco):
    if excluded(path) or DOCS.search(path) or not CODE[eco].search(path):
        return False
    return not NON_PRODUCTION.search(path)


def behaviour(path, eco):
    return production(path, eco) and bool(BEHAVIOUR.search(path) or ECO_BEHAVIOUR[eco].search(path))


def openapi(raw):
    """Verbatim rule of E7_mining/mine2.py: only a top-level version key is a root."""
    try:
        value = json.loads(raw)
        return isinstance(value, dict) and any(isinstance(value.get(k), str) and re.fullmatch(r'(?:2\.0|3\.\d+(?:\.\d+)?(?:[-+][\w.-]+)?)', value[k]) for k in ('openapi', 'swagger'))
    except (ValueError, UnicodeDecodeError):
        return bool(re.search(rb'(?m)^(?:openapi|swagger|[\"\'](?:openapi|swagger)[\"\'])\s*:\s*[\"\']?(?:2\.0|3\.\d+(?:\.\d+)?(?:[-+][\w.-]+)?)[\"\']?\s*(?:#.*)?$', raw))


def refs(raw):
    return [x.decode('utf-8', 'replace') for x in re.findall(rb'\$ref[\"\']?\s*:\s*[\"\']?([^\s\"\',}]+)', raw)]


def annotated(raw, eco):
    """Does this source carry a code-level contract layer for its ecosystem?"""
    text = raw.decode('utf-8', 'replace') if isinstance(raw, bytes) else raw
    if eco == 'ts':
        return bool(TS_IMPORT_NEST.search(text) and TS_USE_NEST.search(text)
                    or TS_IMPORT_TSOA.search(text) and TS_USE_TSOA.search(text)
                    or JSDOC_OPENAPI.search(text))
    return bool(PY_IMPORT_FASTAPI.search(text) and PY_FASTAPI_DOC.search(text)
                or PY_IMPORT_DRF.search(text) and PY_USE_DRF.search(text)
                or PY_IMPORT_FLASK.search(text) and PY_USE_FLASK.search(text))


def rank_candidate(message):
    """mine.rank_candidate(message, []) as called by mine3: correction-cue strength only."""
    return 10 * (3 if STRONG.search(message) else 2 if MEDIUM.search(message) else 1)


def safe_message(message):
    # Commit subjects are kept privately only; attribution trailers never reach a package.
    return re.sub(r'(?i)\b(?:signed-off|co-authored|reviewed|acked|tested|reported|suggested|approved|contributed)-by\s*:.*', '[REDACTED attribution]', message).strip()[:160]


class GitRO:
    """Read-only Git on one bare clone (hardened as in E7_mining/mine.py)."""
    ALLOWED = {'log', 'ls-tree', 'cat-file', 'rev-list', 'show', 'diff', 'rev-parse', 'merge-base', 'diff-tree'}

    def __init__(self, path):
        self.path = Path(path)

    def run(self, *args, stdin=None):
        assert args and args[0] in self.ALLOWED, 'Non-read-only Git command refused'
        env = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_PAGER='cat', GIT_TERMINAL_PROMPT='0', GIT_CONFIG_NOSYSTEM='1',
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_NO_REPLACE_OBJECTS='1', GIT_NO_LAZY_FETCH='1')
        for k in list(env):
            if k in {'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR', 'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES'} \
                    or k.startswith('GIT_CONFIG_') and k not in {'GIT_CONFIG_NOSYSTEM', 'GIT_CONFIG_GLOBAL'}:
                del env[k]
        r = subprocess.run(['git', '--no-pager', '--no-optional-locks', '-c', 'core.hooksPath=/dev/null', '-c', 'core.fsmonitor=false',
                            '--git-dir=' + str(self.path), *args], input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        if r.returncode:
            raise RuntimeError('Read-only git failed: ' + args[0])
        return r.stdout

    def log_raw(self):
        return self.run('log', '--all', '--no-merges', '--no-renames', '--raw', '--no-abbrev', '--date=short',
                        '--format=%x00%H%x09%P%x09%cs%x09%s').decode('utf-8', 'replace')

    def tip(self):
        return self.run('rev-list', '--all', '--max-count=1').decode().strip()

    def ls_tree(self, revision):
        return self.run('ls-tree', '-r', '--name-only', revision).decode('utf-8', 'replace').splitlines()

    def objects(self, names):
        """Batch-read literal objects (oid or rev:path); a missing name maps to None."""
        names = list(dict.fromkeys(names))
        if not names:
            return {}
        raw = self.run('cat-file', '--batch', stdin=('\n'.join(names) + '\n').encode())
        result = {}; offset = 0
        for name in names:
            end = raw.index(b'\n', offset); header = raw[offset:end].split(); offset = end + 1
            if header[-1] == b'missing':
                result[name] = None; continue
            size = int(header[-1]); result[name] = raw[offset:offset + size]
            assert raw[offset + size:offset + size + 1] == b'\n'
            offset += size + 1
        assert offset == len(raw)
        return result


def parse_log(raw):
    """Parse `git log --raw` output (format of GitRO.log_raw) into commit records."""
    commits = []
    for block in raw.split('\0')[1:]:
        lines = block.splitlines()
        if not lines:
            continue
        sha, parents, day, message = lines[0].split('\t', 3)
        changes = []
        for line in lines[1:]:
            if not line.startswith(':') or '\t' not in line:
                continue
            header, path = line.split('\t', 1); fields = header.split()
            old, new, status = fields[2:5]
            changes.append((status, path, old, new))
        commits.append(dict(sha=sha, parents=parents.split(), date=day, message=message, changes=changes))
    return commits


def needed_paths(changes, eco):
    needed = {}
    for _, path, old, new in changes:
        if data_path(path) or production(path, eco):
            needed[path] = [oid for oid in (old, new) if set(oid) != {'0'}]
    return needed


def reachable(objects, revision, roots, targets):
    """Port of mine2.reachable: exact local $ref closure from verified roots at one revision."""
    reached = set(); pending = sorted(roots); graph = {}; verified = []
    while pending:
        names = [revision + ':' + p for p in pending]
        blobs = objects(names); nxt = set()
        for p, name in zip(pending, names):
            raw = blobs.get(name)
            if raw is None or excluded(p):
                continue
            if p in roots and not openapi(raw):
                continue
            reached.add(p)
            if p in roots:
                verified.append(p)
            children = []
            for ref in refs(raw):
                filename = ref.split('#', 1)[0]
                if not filename or re.match(r'^[\w+.-]+:', filename):
                    continue
                child = posixpath.normpath(posixpath.join(posixpath.dirname(p), filename))
                if child.startswith('../') or child.startswith('/') or excluded(child):
                    continue
                children.append(child)
                if child not in reached:
                    nxt.add(child)
            graph[p] = children
        if targets <= reached:
            break
        pending = sorted(nxt - reached)
    return reached & targets, dict(roots=sorted(verified), graph=graph)


def classify_blobs(git, blob_ids, eco):
    out = {}; ids = sorted(blob_ids)
    for start in range(0, len(ids), 150):
        for oid, data in git.objects(ids[start:start + 150]).items():
            out[oid] = (False, False) if data is None else (openapi(data), annotated(data, eco))
    return out


def tip_roots(git):
    roots = set(); tip = git.tip()
    if not tip:
        return roots
    paths = [p for p in git.ls_tree(tip) if data_path(p)]
    for start in range(0, len(paths), 100):
        for name, data in git.objects([tip + ':' + p for p in paths[start:start + 100]]).items():
            if data and openapi(data):
                roots.add(name.split(':', 1)[1])
    return roots


def roles_for(record, needed, classification, roots, git, eco):
    """Role assignment of mine3.discover, with ecosystem rules. Returns (roles, ref_evidence)."""
    roles = {}; fragments = set(); annotation_paths = []
    for path, oids in needed.items():
        kind = []
        if DATA.search(path):
            if any(classification[o][0] for o in oids):
                kind.append('openapi_root')
            else:
                fragments.add(path)
        else:
            if behaviour(path, eco):
                kind.append('production_behaviour')
            if production(path, eco) and any(classification[o][1] for o in oids):
                annotation_paths.append(path)
        if kind:
            roles[path] = kind
    ref_evidence = {}
    if fragments and roots:
        for revision in (record['parent_commit'], record['fix_commit']):
            got, evidence = reachable(git.objects, revision, roots, fragments)
            if got:
                ref_evidence[revision] = evidence
                for path in got:
                    # mine3 appended once per revision (duplicate role); E15 records the role once.
                    if 'openapi_ref' not in roles.setdefault(path, []):
                        roles[path].append('openapi_ref')
    if annotation_paths and roots:
        # As for Go annotations in T50: a code-level contract layer qualifies only alongside a checked-in document.
        present = False
        for revision in (record['parent_commit'], record['fix_commit']):
            if any(d and openapi(d) for d in git.objects([revision + ':' + p for p in sorted(roots)]).values()):
                present = True; break
        if present:
            for path in annotation_paths:
                roles.setdefault(path, []).append('contract_annotations')
    return roles, ref_evidence


def discover(meta, git, eco):
    """mine3.discover with ecosystem rules. Returns (sources, inventory row) for one repository."""
    repo = meta['clone_name']
    commits = parse_log(git.log_raw())
    records = []; blob_ids = set()
    for c in commits:
        if not c['parents'] or not CUE.search(c['message']) or SKIP_MESSAGE.search(c['message']):
            continue
        needed = needed_paths(c['changes'], eco)
        if not needed:
            continue
        blob_ids.update(o for v in needed.values() for o in v)
        records.append(dict(repo=repo, ecosystem=eco, fix_commit=c['sha'], parent_commit=c['parents'][0], date=c['date'],
                            message_excerpt=safe_message(c['message']), stars=meta.get('stars', ''), framework=meta.get('framework', ''),
                            changes=[[s, p] for s, p, _, _ in c['changes']], needed=needed, cue_score=rank_candidate(c['message'])))
    classification = classify_blobs(git, blob_ids, eco)
    roots = {p for r in records for p, oids in r['needed'].items() if DATA.search(p) and any(classification[o][0] for o in oids)}
    roots |= tip_roots(git)
    sources = []
    for r in records:
        roles, ref_evidence = roles_for(r, r.pop('needed'), classification, roots, git, eco)
        cue_score = r.pop('cue_score')
        if not roles:
            continue
        r.update(surface_paths=sorted(roles), path_roles=roles, ref_evidence=ref_evidence, score=cue_score + int(any(OP.search(p) for p in roles)))
        sources.append(r)
    sources.sort(key=lambda r: (-r['score'], r['fix_commit']))
    info = dict(repo=repo, ecosystem=eco, nonmerge_commits=len(commits), pool=len(sources), known_root_paths=len(roots))
    return sources, info


def contract_mode(roots, code_texts):
    """'D' (document consumed by code) when a production source names a root file in a string literal, else 'A'."""
    for root in sorted(roots):
        base = re.escape(posixpath.basename(root))
        pattern = re.compile(r'''["'`][^"'`\n]*\b''' + base + r'''["'`]''')
        for text in code_texts.values():
            if pattern.search(text.decode('utf-8', 'replace') if isinstance(text, bytes) else text):
                return 'D'
    return 'A'


def contract_mode_at(git, revision, eco):
    paths = git.ls_tree(revision)
    roots = set()
    data = [p for p in paths if data_path(p)]
    for start in range(0, len(data), 100):
        for name, raw in git.objects([revision + ':' + p for p in data[start:start + 100]]).items():
            if raw and openapi(raw):
                roots.add(name.split(':', 1)[1])
    code = [p for p in paths if production(p, eco)]
    texts = {}
    for start in range(0, len(code), 200):
        texts.update(git.objects([revision + ':' + p for p in code[start:start + 200]]))
    return contract_mode(roots, {k: v for k, v in texts.items() if v}), sorted(roots)


def selected(eco):
    with (SELECTION_DIR / f'selected_{eco}.tsv').open() as f:
        return list(csv.DictReader(f, delimiter='\t'))


def assign_ids(rows, prefix):
    ranks = Counter()
    for i, r in enumerate(rows, 1):
        ranks[r['repo']] += 1
        r.update(candidate_id=f'{prefix}{i:06}', rank=ranks[r['repo']])
    return rows


PUBLIC = ('candidate_id', 'ecosystem', 'repo', 'rank', 'score', 'surface_paths', 'path_roles')


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as f:
        json.dump(data, f, indent=2, ensure_ascii=False); f.write('\n')


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build_pool(metas_by_eco, git_for):
    """Pure orchestration (testable with fake Git objects). Returns (sources, public pool, inventory)."""
    sources = []; inventory = []
    for eco in ECOSYSTEMS:
        rows = []
        for meta in metas_by_eco.get(eco, []):
            s, info = discover(meta, git_for(meta), eco)
            rows += s; inventory.append(info)
        # Global descending score then SHA within the ecosystem; per-repo rank follows (mine3 rule).
        rows.sort(key=lambda r: (-r['score'], r['fix_commit']))
        sources += assign_ids(rows, f'E15{eco.upper()}')
    pool = [{k: r[k] for k in PUBLIC} for r in sources]
    return sources, pool, inventory


def nocue_candidates(commits, eco, repo, seed):
    """Seeded order over cue-free, non-skip, non-merge commits touching a data or production path (path level only)."""
    eligible = [c for c in commits if c['parents'] and not CUE.search(c['message']) and not SKIP_MESSAGE.search(c['message'])
                and needed_paths(c['changes'], eco)]
    eligible.sort(key=lambda c: hmac.new(seed.encode(), (repo + ':' + c['sha']).encode(), hashlib.sha256).digest())
    return eligible


def round_robin(lists, k):
    """Take k items: first of every list in order, then second, ...; exhausted lists are skipped."""
    out = []; depth = 0
    while len(out) < k and any(depth < len(x) for x in lists):
        for x in lists:
            if depth < len(x) and len(out) < k:
                out.append(x[depth])
        depth += 1
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('action', choices=['pool', 'nocue-sample']); a = ap.parse_args()
    metas = {eco: selected(eco) for eco in ECOSYSTEMS}
    gits = {}

    def git_for(meta):
        if meta['clone_name'] not in gits:
            path = UPSTREAM / (meta['clone_name'] + '.git')
            assert path.is_dir(), 'Missing local clone: ' + meta['clone_name']
            gits[meta['clone_name']] = GitRO(path)
        return gits[meta['clone_name']]

    if a.action == 'pool':
        outputs = [HERE / 'pool_e15.json', HERE / 'freeze_e15.json', HERE / 'pool_e15_inventory.json', KEY / 'pool_e15_sources.json']
        assert all(not p.exists() for p in outputs), 'Refusing to replace frozen pool'
        sources, pool, inventory = build_pool(metas, git_for)
        for row in inventory:
            print(json.dumps(row), flush=True)
        dump(KEY / 'pool_e15_sources.json', sources); dump(HERE / 'pool_e15.json', pool); dump(HERE / 'pool_e15_inventory.json', inventory)
        dump(HERE / 'freeze_e15.json', dict(
            pool_sha256=sha_file(HERE / 'pool_e15.json'), source_sha256=sha_file(KEY / 'pool_e15_sources.json'),
            code_sha256=sha_file(Path(__file__)), selection_sha256={eco: sha_file(SELECTION_DIR / f'selected_{eco}.tsv') for eco in ECOSYSTEMS},
            counts={eco: sum(r['ecosystem'] == eco for r in pool) for eco in ECOSYSTEMS},
            before_review=True,
            rule='E15: T50 cue + role rule with TS/Py path and contract-layer rules; descending score then SHA per ecosystem; per-repo rank'))
    else:
        out = KEY / 'nocue_sample_e15.json'
        assert not out.exists(), 'Refusing to replace the frozen no-cue sample'
        seed = (HERE / 'seed_e15.txt').read_text().strip()
        sample = []
        for eco in ECOSYSTEMS:
            lists = []
            for meta in metas[eco]:
                lists.append([(meta['clone_name'], c) for c in nocue_candidates(parse_log(git_for(meta).log_raw()), eco, meta['clone_name'], seed)])
            # Exactly NOCUE_PER_ECOSYSTEM commits (if available), spread round-robin over repositories in selection order.
            for repo, c in round_robin(lists, NOCUE_PER_ECOSYSTEM):
                sample.append(dict(ecosystem=eco, repo=repo, fix_commit=c['sha'], parent_commit=c['parents'][0],
                                   date=c['date'], message_excerpt=safe_message(c['message']), changes=[[s, p] for s, p, _, _ in c['changes']]))
        dump(out, sample)
        print(json.dumps(dict(nocue_sample=len(sample), sha256=sha_file(out))))


if __name__ == '__main__':
    main()
