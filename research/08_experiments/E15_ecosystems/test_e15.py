#!/usr/bin/python3
"""Offline tests for E15. No git binary, no gh, no network, no key/ or _external/ access.
Run: /usr/bin/python3 -I -B 08_experiments/E15_ecosystems/test_e15.py"""
import base64
import csv
import hashlib
import io
import json
from pathlib import Path
import random
import runpy
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
M = runpy.run_path(str(HERE / 'mine_e15.py'))
S = runpy.run_path(str(HERE / 'select_repos.py'))
R = runpy.run_path(str(HERE / 'review_e15.py'))
B = runpy.run_path(str(HERE / 'build_e15.py'))
SC = runpy.run_path(str(HERE / 'score_e15.py'))


def oid(data):
    return hashlib.sha1(data).hexdigest()


class FakeGit:
    """commits: list of (sha, parent or None, date, message, {path: bytes}) full snapshots, oldest first."""

    def __init__(self, commits):
        self.snap = {}; self.store = {}; self.order = []
        prev = {}
        for sha, parent, day, msg, files in commits:
            self.snap[sha] = dict(files); self.order.append((sha, parent, day, msg, prev, files))
            for data in files.values():
                self.store[oid(data)] = data
            prev = files

    def log_raw(self):
        out = []
        for sha, parent, day, msg, before, after in reversed(self.order):
            lines = [f'{sha}\t{parent or ""}\t{day}\t{msg}']
            for path in sorted(set(before) | set(after)):
                a, b = before.get(path), after.get(path)
                if a == b:
                    continue
                old = oid(a) if a is not None else '0' * 40; new = oid(b) if b is not None else '0' * 40
                status = 'A' if a is None else 'D' if b is None else 'M'
                lines.append(f':100644 100644 {old} {new} {status}\t{path}')
            out.append('\0' + '\n'.join(lines) + '\n')
        return ''.join(out)

    def tip(self):
        return self.order[-1][0] if self.order else ''

    def ls_tree(self, rev):
        return sorted(self.snap[rev])

    def objects(self, names):
        out = {}
        for n in dict.fromkeys(names):
            if ':' in n:
                rev, path = n.split(':', 1); out[n] = self.snap.get(rev, {}).get(path)
            else:
                out[n] = self.store.get(n)
        return out


SPEC = b'openapi: 3.0.0\ninfo:\n  title: t\n  version: "1"\npaths:\n  /users:\n    get:\n      responses:\n        "200":\n          $ref: "./components/users.yaml#/UserList"\n'
FRAG = b'UserList:\n  type: array\n'
CTRL = b"import { Controller, Get } from '@nestjs/common';\n@Controller('users')\nexport class UsersController {\n  @Get() list() { return []; }\n}\n"
CTRL2 = CTRL.replace(b'return []', b'return [1]')
DTO = b"import { ApiProperty } from '@nestjs/swagger';\nexport class UserDto {\n  @ApiProperty({ required: false }) name: string;\n}\n"
DTO2 = DTO.replace(b'required: false', b'required: true')
H = lambda n: hashlib.sha1(str(n).encode()).hexdigest()


def ts_repo():
    base = {'openapi.yaml': SPEC, 'components/users.yaml': FRAG, 'src/users/users.controller.ts': CTRL, 'src/users/user.dto.ts': DTO, 'README.md': b'x'}
    c = []
    c.append((H(1), None, '2025-01-01', 'initial', dict(base)))
    s2 = dict(base, **{'src/users/users.controller.ts': CTRL2}); c.append((H(2), H(1), '2025-02-01', 'fix users list response', s2))
    s3 = dict(s2, **{'openapi.yaml': SPEC.replace(b'"200"', b'"201"')}); c.append((H(3), H(2), '2025-02-02', 'align spec status for users', s3))
    s4 = dict(s3, **{'README.md': b'y'}); c.append((H(4), H(3), '2025-02-03', 'fix typo in readme', s4))
    s5 = dict(s4, **{'src/users/users.controller.ts': CTRL}); c.append((H(5), H(4), '2025-02-04', 'bump deps and fix', s5))
    s6 = dict(s5, **{'components/users.yaml': FRAG + b'  items: {}\n'}); c.append((H(6), H(5), '2025-02-05', 'fix user list schema', s6))
    s7 = dict(s6, **{'src/users/user.dto.ts': DTO2}); c.append((H(7), H(6), '2025-02-06', 'correct dto docs', s7))
    # Cue-free commits (formerly channel P material): never candidates.
    s8 = dict(s7, **{'openapi.yaml': SPEC.replace(b'/users', b'/members')}); c.append((H(8), H(7), '2025-03-01', 'rename users path in api (#12)', s8))
    s9 = dict(s8, **{'src/users/users.controller.ts': CTRL.replace(b"'users'", b"'members'")}); c.append((H(9), H(8), '2025-03-05', 'members controller (#12)', s9))
    return FakeGit(c)


class VerbatimTests(unittest.TestCase):
    def test_patterns_copied_from_t50_code(self):
        mine = (ROOT / 'E7_mining/mine.py').read_text(); mine2 = (ROOT / 'E7_mining/mine2.py').read_text()
        for name in ('CUE', 'STRONG', 'MEDIUM', 'OP'):
            self.assertIn("re.compile(r'" + M[name].pattern + "'", mine, name)
        for name in ('SKIP_MESSAGE', 'EXCLUDE', 'DOCS', 'BEHAVIOUR'):
            self.assertIn("re.compile(r'" + M[name].pattern + "'", mine2, name)
        self.assertIn(r"re.fullmatch(r'(?:2\.0|3\.\d+(?:\.\d+)?(?:[-+][\w.-]+)?)',value[k])", mine2)

    def test_licence_class_matches_t50(self):
        t50 = (ROOT / 'E7_mining/review_t50.py').read_text()
        own = (HERE / 'select_repos.py').read_text()
        for needle in ("business source licen[cs]e|server side public licen[cs]e", "'permission to use, copy, modify, and/or distribute'"):
            self.assertIn(needle, t50); self.assertIn(needle, own)
        lc = S['licence_class']
        self.assertEqual(lc('Apache License\nVersion 2.0'), 'Apache-2.0')
        self.assertEqual(lc('Permission is hereby granted, free of charge'), 'MIT')
        self.assertEqual(lc('Business Source License 1.1'), 'RESTRICTIVE')
        self.assertEqual(lc('Apache License 2.0 with Commons Clause'), 'RESTRICTIVE')
        self.assertEqual(lc('all rights reserved'), 'UNKNOWN')

    def test_e14_tasks_frozen_hashes(self):
        for name, digest in B['TASK_SHA256'].items():
            self.assertEqual(hashlib.sha256((ROOT / 'E14_blindall' / name).read_bytes()).hexdigest(), digest)


class PathRuleTests(unittest.TestCase):
    def test_production_and_behaviour(self):
        p, b, x = M['production'], M['behaviour'], M['excluded']
        self.assertTrue(b('src/users/users.controller.ts', 'ts'))
        self.assertTrue(b('apps/api/src/auth/auth.guard.ts', 'ts'))
        self.assertFalse(p('src/users/users.controller.spec.ts', 'ts'))
        self.assertFalse(p('src/types/global.d.ts', 'ts'))
        self.assertFalse(p('frontend/src/api.ts', 'ts'))
        self.assertFalse(p('jest.config.ts', 'ts'))
        self.assertFalse(p('src/users/users.controller.ts', 'py'))
        self.assertTrue(b('app/api/routes/items.py', 'py'))
        self.assertTrue(b('project/users/views.py', 'py'))
        self.assertTrue(b('app/schemas/user.py', 'py'))
        self.assertFalse(p('tests/test_items.py', 'py'))
        self.assertFalse(p('app/test_items.py', 'py'))
        self.assertFalse(p('app/migrations/0001_initial.py', 'py'))
        self.assertFalse(p('manage.py', 'py'))
        self.assertTrue(x('node_modules/x/openapi.yaml'))
        self.assertFalse(M['data_path']('package.json'))
        self.assertTrue(M['data_path']('docs/openapi.json'))

    def test_openapi_root(self):
        self.assertTrue(M['openapi'](SPEC))
        self.assertTrue(M['openapi'](b'{"swagger": "2.0", "paths": {}}'))
        self.assertFalse(M['openapi'](FRAG))
        self.assertFalse(M['openapi'](b'{"x-openapi": "3.0.0"}'))


class AnnotationTests(unittest.TestCase):
    def test_typescript(self):
        a = M['annotated']
        self.assertTrue(a(DTO, 'ts'))
        self.assertFalse(a(CTRL, 'ts'))  # routing decorators alone are not a contract layer
        self.assertTrue(a(b"import { Route, Get, Response } from 'tsoa';\n@Route('u')\n@Response(404)\n", 'ts'))
        self.assertTrue(a(b"/**\n * @openapi\n * /users:\n *   get:\n */\nrouter.get('/users', h)\n", 'ts'))
        self.assertFalse(a(b"// @ApiProperty() without the import\n@ApiProperty()\n", 'ts'))

    def test_python(self):
        a = M['annotated']
        fast = b'from fastapi import APIRouter\nrouter = APIRouter()\n@router.get(\n    "/items/{id}",\n    response_model=Item,\n    responses={404: {"model": Msg}},\n)\ndef read(id: int): ...\n'
        self.assertTrue(a(fast, 'py'))
        self.assertFalse(a(b'from fastapi import APIRouter\n@router.get("/items")\ndef read(): ...\n', 'py'))
        self.assertTrue(a(b'from drf_spectacular.utils import extend_schema\n@extend_schema(responses=S)\ndef get(self): ...\n', 'py'))
        self.assertTrue(a(b'from flask_smorest import Blueprint\n@blp.response(200, S)\ndef get(): ...\n', 'py'))
        self.assertFalse(a(b'@extend_schema(responses=S)\n', 'py'))


class DiscoverTests(unittest.TestCase):
    def setUp(self):
        self.git = ts_repo()
        self.s, self.info = M['discover'](dict(clone_name='acme__users', stars='99', framework='nestjs'), self.git, 'ts')

    def test_candidates(self):
        got = {r['fix_commit']: r for r in self.s}
        self.assertIn(H(2), got); self.assertEqual(got[H(2)]['path_roles'], {'src/users/users.controller.ts': ['production_behaviour']})
        self.assertIn('openapi_root', got[H(3)]['path_roles']['openapi.yaml'])
        self.assertEqual(got[H(3)]['score'], 31)  # strong cue 'align' (30) + OP bit ('openapi' is an OP token)
        self.assertEqual(got[H(2)]['score'], 21)  # medium cue 'fix' (20) + OP bit ('controller')
        self.assertNotIn(H(4), got)  # README only
        self.assertNotIn(H(5), got)  # bump: skipped message
        self.assertEqual(got[H(6)]['path_roles'], {'components/users.yaml': ['openapi_ref']})
        self.assertIn('contract_annotations', got[H(7)]['path_roles']['src/users/user.dto.ts'])
        self.assertNotIn(H(8), got); self.assertNotIn(H(9), got)  # cue-free: never candidates (no channel P)
        self.assertEqual(sorted(got), sorted([H(2), H(3), H(6), H(7)]))
        self.assertEqual([r['fix_commit'] for r in self.s], sorted(got, key=lambda s: (-got[s]['score'], s)))
        self.assertEqual(self.info['known_root_paths'], 1); self.assertEqual(self.info['pool'], 4)
        self.assertTrue(all('cue_score' not in r and 'needed' not in r for r in self.s))

    def test_pool_ids_and_public_fields(self):
        sources, pool, inv = M['build_pool']({'ts': [dict(clone_name='acme__users', stars='99', framework='nestjs')]}, lambda m: self.git)
        self.assertTrue(all(set(r) == set(M['PUBLIC']) for r in pool))
        self.assertNotIn('channel', M['PUBLIC'])
        self.assertEqual([r['candidate_id'] for r in pool], [f'E15TS{i:06}' for i in range(1, 5)])
        self.assertEqual([r['rank'] for r in pool], [1, 2, 3, 4])

    def test_contract_mode(self):
        self.assertEqual(M['contract_mode'](['spec/openapi.yaml'], {'app.py': b"connexion.App(__name__).add_api('openapi.yaml')"}), 'D')
        self.assertEqual(M['contract_mode'](['openapi.json'], {'main.ts': b"SwaggerModule.setup('docs', app, doc)"}), 'A')
        self.assertEqual(M['contract_mode_at'](self.git, H(1), 'ts'), ('A', ['openapi.yaml']))

    def test_nocue_sample_is_seeded_and_cue_free(self):
        commits = M['parse_log'](self.git.log_raw())
        a = M['nocue_candidates'](commits, 'ts', 'r', 'seed'); b = M['nocue_candidates'](list(reversed(commits)), 'ts', 'r', 'seed')
        self.assertEqual([c['sha'] for c in a], [c['sha'] for c in b])
        self.assertEqual(sorted(c['sha'] for c in a), sorted([H(8), H(9)]))  # initial has no parent; README-only, bump and cue commits excluded
        self.assertTrue(all(not M['CUE'].search(c['message']) for c in a))

    def test_round_robin_exact_k(self):
        lists = [['a1', 'a2', 'a3'], ['b1'], [], ['c1', 'c2']]
        self.assertEqual(M['round_robin'](lists, 5), ['a1', 'b1', 'c1', 'a2', 'c2'])
        self.assertEqual(M['round_robin'](lists, 60), ['a1', 'b1', 'c1', 'a2', 'c2', 'a3'])
        self.assertEqual(len(M['round_robin']([list(range(10))] * 25, 60)), 60)


class SelectionTests(unittest.TestCase):
    def meta(self, **kw):
        m = {c: '' for c in S['META_COLUMNS']}
        m.update(ecosystem='ts', repo='o/r', clone_name='o__r', stars='80', language='TypeScript', licence_spdx='MIT', licence_head='MIT',
                 archived='False', fork='False', size_kb='1000', commits='500', spec_verified='1', framework='nestjs')
        m.update(kw); return m

    def test_name_screen(self):
        self.assertEqual(S['name_screen'](dict(repo='o/nestjs-boilerplate', topics=[])), ['boilerplate'])
        self.assertEqual(S['name_screen'](dict(repo='o/shop-api', topics=['realworld'])), ['realworld'])
        self.assertEqual(S['name_screen'](dict(repo='o/shop-api', topics=['nestjs', 'rest-api'])), [])

    def test_screen_reasons(self):
        row = dict(repo='o/fastapi-template', stars=10, language='Python', licence_spdx='BUSL-1.1', archived=False, fork=True, size_kb=10, topics=[])
        keep, out = S['screen']([row], 'py', {'x/y'})
        self.assertFalse(keep); self.assertEqual(out[0]['reasons'], 'NAME_TOPIC:template;ARCHIVED_OR_FORK;STARS;LICENCE:BUSL-1.1')
        keep, out = S['screen']([dict(row, repo='X/Y', stars=60, licence_spdx='NOASSERTION', fork=False)], 'py', {'x/y'})
        self.assertEqual(out[0]['reasons'], 'PRIOR_STUDY_REPOSITORY')

    def test_prior_repos_file(self):
        prior = S['prior_repositories'](HERE / 'prior_repos.txt')   # supervisor-written: clone_name<TAB>owner/name
        self.assertGreaterEqual(len(prior), 50)
        self.assertTrue(all('/' in p for p in prior))
        self.assertTrue(S['is_prior']('Traccar/Traccar', prior)); self.assertTrue(S['is_prior']('apigee/registry', prior))
        self.assertFalse(S['is_prior']('someone/answer', prior))   # bare-name collision is not an exclusion when owner/name is known
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'prior.txt'; p.write_text('# c\nlonely-clone\nx\tOwn/Name\n')
            got = S['prior_repositories'](p)
            self.assertEqual(got, {'lonely-clone', 'own/name'}); self.assertTrue(S['is_prior']('any/lonely-clone', got))

    def test_gh_cache_pacing_backoff_404(self):
        class Proc:
            def __init__(self, code, out=b'', err=b''):
                self.returncode, self.stdout, self.stderr = code, out, err
        script = {'search/repositories': [Proc(1, err=b'HTTP 403: API rate limit exceeded'), Proc(0, b'{"items":[]}')],
                  'repos/o/missing': [Proc(1, err=b'gh: Not Found (HTTP 404)')],
                  'repos/o/r': [Proc(0, b'{"a":1}')], 'repos/o/down': [Proc(1, err=b'HTTP 502')] * 10}
        calls, sleeps, now = [], [], [100.0]
        def runner(argv):
            self.assertEqual(argv[:2], ['gh', 'api'])
            calls.append(argv[-1]); return script[argv[-1]].pop(0)
        def sleep(s):
            sleeps.append(round(s, 3)); now[0] += s
        with tempfile.TemporaryDirectory() as t:
            g = S['Gh'](cache=Path(t) / 'gh', runner=runner, sleep=sleep, clock=lambda: now[0])
            self.assertEqual(g('-X', 'GET', 'search/repositories'), b'{"items":[]}')
            self.assertIn(S['BACKOFF'][0], sleeps)                          # backoff after the 403, then success
            self.assertEqual(g('-X', 'GET', 'search/repositories'), b'{"items":[]}')   # cached: no new call
            self.assertEqual(calls.count('search/repositories'), 2)
            g2 = S['Gh'](cache=Path(t) / 'gh', runner=runner, sleep=sleep, clock=lambda: now[0])
            self.assertEqual(g2('-X', 'GET', 'search/repositories'), b'{"items":[]}'); self.assertEqual(g2.network_calls, 0)   # resumable
            for _ in range(2):
                with self.assertRaises(S['NotFound']):
                    g('repos/o/missing')                                   # second time: cached 404
            self.assertEqual(calls.count('repos/o/missing'), 1)
            self.assertEqual(g('repos/o/r'), b'{"a":1}')
            sleeps.clear()
            with self.assertRaises(RuntimeError):
                g('repos/o/down')
            self.assertEqual(calls.count('repos/o/down'), len(S['BACKOFF']) + 1)
            self.assertEqual([s for s in sleeps if s >= 15], list(S['BACKOFF']))
            index = [json.loads(l) for l in (Path(t) / 'gh/index.jsonl').read_text().splitlines()]
            self.assertEqual([r['status'] for r in index], ['ok', '404', 'ok'])   # failures are never cached

    def test_gh_paces_search(self):
        class Proc:
            returncode, stdout, stderr = 0, b'{}', b''
        sleeps, now = [], [0.0]
        def sleep(s):
            sleeps.append(s); now[0] += s
        with tempfile.TemporaryDirectory() as t:
            g = S['Gh'](cache=Path(t), runner=lambda argv: Proc(), sleep=sleep, clock=lambda: now[0])
            for page in range(1, 4):
                g('search/repositories', '-f', f'page={page}')
            self.assertEqual(len(sleeps), 2); self.assertTrue(all(abs(s - S['SEARCH_INTERVAL']) < 1e-9 for s in sleeps))

    def test_criteria(self):
        c = S['criteria']
        self.assertEqual(c(self.meta(), 'ts'), [])
        self.assertEqual(c(self.meta(spec_verified='0'), 'ts'), ['C1_NO_VERIFIED_OPENAPI_AT_HEAD'])
        self.assertEqual(c(self.meta(commits='299', framework='', licence_head='UNKNOWN'), 'ts'), ['C3_COMMITS', 'C6_LICENCE', 'C7_NO_SERVER_FRAMEWORK'])
        self.assertEqual(c(self.meta(error='RuntimeError'), 'ts'), ['ERROR'])

    def test_select_seeded_and_capped(self):
        rows = [self.meta(repo=f'o/r{i}') for i in range(30)] + [self.meta(repo='o/bad', spec_verified='0')]
        a, ex = S['select'](rows, 'ts', 'a' * 64, n=25); b, _ = S['select'](list(reversed(rows)), 'ts', 'a' * 64, n=25)
        self.assertEqual([m['repo'] for m in a], [m['repo'] for m in b]); self.assertEqual(len(a), 25)
        self.assertEqual(sum(m['reasons'] == 'NOT_DRAWN_BEYOND_N_MAX' for m in ex), 5)
        c, _ = S['select'](rows, 'ts', 'b' * 64, n=25)
        self.assertNotEqual([m['repo'] for m in a], [m['repo'] for m in c])

    def test_frameworks(self):
        self.assertEqual(S['ts_framework']([b'{"dependencies":{"@nestjs/core":"10","@nestjs/swagger":"7"}}']), ('nestjs', ['@nestjs/swagger']))
        self.assertEqual(S['ts_framework']([b'{"dependencies":{"express":"4"},"devDependencies":{"swagger-jsdoc":"6"}}']), ('express', ['swagger-jsdoc']))
        self.assertEqual(S['ts_framework']([b'{"devDependencies":{"express":"4"}}', b'not json']), ('', []))
        self.assertEqual(S['py_framework']([b'fastapi>=0.110\nuvicorn\n']), ('fastapi', ['fastapi']))
        self.assertEqual(S['py_framework']([b'[tool.poetry.dependencies]\nDjango = "^5"\ndjangorestframework = "^3"\ndrf_spectacular = "*"\n']), ('drf', ['djangorestframework', 'drf-spectacular']))
        self.assertEqual(S['py_framework']([b'install_requires=["flask", "flask-smorest"]']), ('flask-openapi', ['flask-smorest']))
        self.assertEqual(S['py_framework']([b'flask\nrequests\n']), ('', []))
        self.assertEqual(S['py_framework']([b'connexion[swagger-ui]==3\n']), ('connexion', ['connexion']))

    def fake_gh(self, spec=SPEC, licence='MIT', calls=None):
        def call(*args):
            calls is not None and calls.append(args)
            target = args[-1]
            if target == 'repos/o/r':
                return json.dumps(dict(stargazers_count=70, language='TypeScript', license=dict(spdx_id=licence), archived=False, fork=False, size=900,
                                       default_branch='main', created_at='2020-01-01T00:00:00Z', pushed_at='2026-11-01T00:00:00Z')).encode()
            if target.startswith('repos/o/r/git/trees/'):
                return json.dumps(dict(truncated=False, tree=[dict(path=p, type='blob') for p in ['api/openapi.yaml', 'test/openapi.yaml', 'package.json', 'src/main.ts']])).encode()
            if target.startswith('repos/o/r/contents/api/openapi.yaml'):
                return spec
            if target.startswith('repos/o/r/contents/package.json'):
                return b'{"dependencies":{"@nestjs/core":"10"}}'
            if target.startswith('repos/o/r/commits'):
                return b'HTTP/2.0 200 OK\nLink: <https://api.github.com/repositories/1/commits?per_page=1&sha=main&page=2>; rel="next", <https://api.github.com/repositories/1/commits?per_page=1&sha=main&page=812>; rel="last"\n\n[]'
            if target == 'repos/o/r/license':
                return json.dumps(dict(content=base64.b64encode(b'Apache License\nVersion 2.0').decode())).encode()
            raise AssertionError(target)
        return call

    def test_check_with_fixture(self):
        m = S['check'](dict(repo='o/r'), 'ts', self.fake_gh())
        self.assertEqual((m['spec_candidates'], m['spec_verified'], m['spec_example'], m['framework'], m['commits'], m['licence_head']),
                         (1, 1, 'api/openapi.yaml', 'nestjs', 812, 'MIT'))
        self.assertEqual(S['criteria'](m, 'ts'), [])
        m = S['check'](dict(repo='o/r'), 'ts', self.fake_gh(licence='NOASSERTION'))
        self.assertEqual(m['licence_head'], 'Apache-2.0')

    def test_check_licence_404_is_unknown(self):
        base = self.fake_gh(licence='NOASSERTION')
        def call(*args):
            if args[-1] == 'repos/o/r/license':
                raise S['NotFound']('license')
            return base(*args)
        m = S['check'](dict(repo='o/r'), 'ts', call)
        self.assertEqual((m['licence_head'], m['error']), ('UNKNOWN', '')); self.assertEqual(S['criteria'](m, 'ts'), ['C6_LICENCE'])

    def test_check_stops_without_verified_spec(self):
        calls = []
        m = S['check'](dict(repo='o/r'), 'ts', self.fake_gh(spec=b'title: not a spec\n', calls=calls))
        self.assertEqual(m['spec_verified'], 0); self.assertEqual(len(calls), 3)

    def test_search_paginates_and_dedups(self):
        pages = []
        def call(*args):
            page = int([a for a in args if a.startswith('page=')][0][5:]); pages.append(page)
            n = 100 if page == 1 else 3
            items = [dict(full_name=f'o/r{page}_{i}' if i else 'o/same', stargazers_count=60, language='TypeScript', license=None, archived=False,
                          fork=False, size=1, default_branch='main', created_at='2020-01-01', pushed_at='2026-02-01', topics=['nestjs']) for i in range(n)]
            return json.dumps(dict(items=items)).encode()
        rows = S['search']('ts', call)
        self.assertEqual(len(pages), 2 * len(S['queries']('ts')))
        self.assertEqual(len(rows), 1 + 99 + 2)
        self.assertEqual(rows[0]['licence_spdx'], 'NONE')


class ReviewTests(unittest.TestCase):
    def rows(self):
        out = []
        for repo, n in (('a', 3), ('b', 1), ('c', 2)):
            for k in range(1, n + 1):
                out.append(dict(candidate_id=f'{repo}{k}', repo=repo, rank=k, ecosystem='ts'))
        return out

    def test_constants_as_decided(self):
        self.assertEqual((R['TARGET'], R['REVIEW_CAP'], R['REPO_CAP'], R['FIX_CAP'], R['BOTH_CAP']), (60, 1500, 10, 2, 25))
        self.assertEqual(S['N_MAX'], 25)
        self.assertIn("'/run/media/afridi/Shared Data/api_research_upstream_e15'", (HERE / 'mine_e15.py').read_text())

    def test_round_robin(self):
        self.assertEqual([r['candidate_id'] for r in R['plan'](self.rows(), ['c', 'a', 'b'])], ['c1', 'a1', 'b1', 'c2', 'a2', 'a3'])

    def test_next_candidate_rules(self):
        p = R['plan'](self.rows(), ['a', 'b', 'c']); nc = R['next_candidate']
        self.assertEqual(nc(p, set(), []), (p[0], 'next'))
        self.assertEqual(nc(p, set(), [], stopped=True), (None, 'stopped'))
        full = [dict(repo='a', truth_direction='SPEC')] * R['REPO_CAP']
        self.assertEqual(nc(p, set(), full)[0]['repo'], 'b')
        full_both = [dict(repo='a', truth_direction='BOTH')] * R['REPO_CAP']
        self.assertEqual(nc(p, set(), full_both)[0]['repo'], 'b')  # BOTH items count toward the repository cap
        both = [dict(repo='x', truth_direction='BOTH')] * 80
        self.assertEqual(nc(p, set(), both)[1], 'next')  # ... but never toward the target
        target = [dict(repo=f'x{i}', truth_direction='IMPL' if i % 2 else 'SPEC') for i in range(R['TARGET'])]
        self.assertEqual(nc(p, set(), target), (None, 'target'))
        self.assertEqual(nc(p, set(), target[:-1])[1], 'next')
        self.assertEqual(nc(p, {r['candidate_id'] for r in p}, []), (None, 'exhausted'))

    def test_budget_finishes_round(self):
        rows = [dict(candidate_id=f'{r}{k}', repo=r, rank=k) for k in range(1, 4) for r in 'ab']
        p = R['plan'](rows, ['a', 'b']); g = R['next_candidate'].__globals__; old = g['REVIEW_CAP']
        try:
            g['REVIEW_CAP'] = 3
            self.assertEqual(R['next_candidate'](p, {'a1', 'b1', 'a2'}, []), (p[3], 'next'))  # b2 completes round 2
            self.assertEqual(R['next_candidate'](p, {'a1', 'b1', 'a2', 'b2'}, []), (None, 'budget'))
        finally:
            g['REVIEW_CAP'] = old

    def test_accept_spec_validation(self):
        good = dict(candidate_id='E15TS000001', operation='GET /users/{id}', x='a', y='b', direction='IMPL', contract_kind='openapi_yaml',
                    family='status.not_found', contract=[['openapi.yaml', 'x']], implementation=[['a.ts', 'y']])
        R['check_spec'](good)
        for bad in (dict(good, direction='NONE'), dict(good, operation='users'), dict(good, channel='P'), dict(good, confidence=4)):
            with self.assertRaises(AssertionError):
                R['check_spec'](bad)

    def test_funnel(self):
        decs = [dict(ecosystem='ts', reason_code=c) for c in ('ACCEPT', 'BOTH_CHANGED_PARENT_MISMATCH', 'NO_PARENT_MISMATCH', 'NO_PARENT_MISMATCH')]
        its = [dict(ecosystem='ts', truth_direction=d, contract_mode='A', framework='nestjs') for d in ('SPEC', 'BOTH')]
        f = R['funnel'](decs, its, [dict(ecosystem='ts', reason_code='BOTH_CAP')])
        self.assertEqual(f['ts']['reason_codes'], {'ACCEPT': 1, 'BOTH_CHANGED_PARENT_MISMATCH': 1, 'NO_PARENT_MISMATCH': 2})
        self.assertEqual((f['ts']['directions'], f['ts']['capped'], f['py']['reviewed']), ({'BOTH': 1, 'SPEC': 1}, {'BOTH_CAP': 1}, 0))

    def test_caps_and_codes(self):
        ops = [dict(operation=o, truth_direction=d) for o, d in (('POST /b', 'BOTH'), ('GET /a', 'SPEC'), ('GET /c', 'IMPL'))]
        keep, fix, repo = R['select_operations'](ops, 10)
        self.assertEqual([r['operation'] for r in keep], ['GET /a', 'GET /c']); self.assertEqual([r['operation'] for r in fix], ['POST /b'])
        keep, fix, repo = R['select_operations'](ops, 1)
        self.assertEqual(([r['operation'] for r in keep], [r['operation'] for r in repo]), (['GET /a'], ['GET /c']))
        b = [dict(operation='X', truth_direction='BOTH')]
        self.assertEqual(R['apply_both_cap'](b, []), (b, []))
        self.assertEqual(R['apply_both_cap'](b, [dict(truth_direction='BOTH')] * R['BOTH_CAP']), ([], b))
        self.assertEqual(R['decision_code'](b, []), 'BOTH_CHANGED_PARENT_MISMATCH')
        self.assertEqual(R['decision_code']([], b), 'BOTH_CHANGED_PARENT_MISMATCH')
        self.assertEqual(R['decision_code'](b + [dict(truth_direction='IMPL')], []), 'ACCEPT')
        self.assertEqual(R['proposition']('GET /a', 'X', 'Y'), 'GET /a: contract says X; implementation does Y')
        self.assertTrue(R['item_id']('E15TSS000001', 'GET /a').startswith('N15_E15TSS000001_'))
        with self.assertRaises(AssertionError):
            R['check_reason'](' '.join(['w'] * 26))
        self.assertNotIn('BOTH_CHANGED_PARENT_MISMATCH', R['REJECT_CODES']); self.assertIn('BOTH_CHANGED_TO_NEW_BEHAVIOUR', R['REJECT_CODES'])


class BuildTests(unittest.TestCase):
    def test_ts_comment_marker(self):
        data = b'a\n# [REDACTED attribution]\nb\n'
        self.assertEqual(B['ts_comment_marker'](data, 'src/x.ts'), b'a\n// [REDACTED attribution]\nb\n')
        self.assertEqual(B['ts_comment_marker'](data, 'app/x.py'), data)

    def test_import_targets(self):
        tree = {'src/users/users.controller.ts', 'src/users/dto/create-user.dto.ts', 'src/users/users.service.ts', 'src/common/constants.ts',
                'app/api/items.py', 'app/schemas/item.py', 'app/crud.py', 'app/api/deps.py'}
        ts = b"import { CreateUserDto } from './dto/create-user.dto';\nimport { UsersService } from './users.service';\nimport { X } from '../common/constants';\n"
        self.assertEqual(B['import_targets'](ts.decode(), 'src/users/users.controller.ts', tree, 'ts'), ['src/common/constants.ts', 'src/users/dto/create-user.dto.ts'])
        py = 'from app.schemas.item import Item\nfrom app import crud\nfrom .deps import get_db\n'
        self.assertEqual(B['import_targets'](py, 'app/api/items.py', tree, 'py'), ['app/api/deps.py', 'app/schemas/item.py'])

    def test_helper_choice_cap(self):
        sel, left = B['helper_choice'](['a', 'b'], ['c'], [f'h{i}' for i in range(9)])
        self.assertEqual(len(sel), 8); self.assertEqual(len(left), 4)
        with self.assertRaises(AssertionError):
            B['helper_choice']([str(i) for i in range(9)], [], [])

    def test_relabel_strips_proposition(self):
        files = {'X01/contract/openapi.yaml': b'c', 'X02/impl/a.ts': b'i', 'items.csv': b'item_id,repo,operation,proposition\n', 'README.md': b'old'}
        keys = [dict(item_id='X02', repo='r', operation='GET /a', proposition='GET /a: contract says x; implementation does y'),
                dict(item_id='X01', repo='r', operation='GET /b', proposition='p')]
        out, new, conv = B['relabel'](files, keys, ['X01', 'X02'])
        self.assertEqual(conv, {'X01': 'G001', 'X02': 'G002'})
        self.assertEqual(sorted(out), ['G001/contract/openapi.yaml', 'G002/impl/a.ts', 'README.md', 'items.csv'])
        self.assertEqual(out['items.csv'], b'item_id,repo,operation\nG001,r,GET /b\nG002,r,GET /a\n')
        self.assertNotIn(b'proposition', out['README.md'])

    def test_write_match_code_stages(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t); pkg = t / 'e15_blind'; items = []
            for i in range(1, 17):
                iid = f'G{i:03}'; items.append(dict(item_id=iid, repo='r', operation=f'GET /x{i}'))
                (pkg / iid / 'contract').mkdir(parents=True); (pkg / iid / 'contract/openapi.yaml').write_bytes(b'c')
                (pkg / iid / 'impl').mkdir(); (pkg / iid / 'impl/a.ts').write_bytes(b'i')
            (pkg / 'items.csv').write_bytes(B['cb'](B['PUBLIC_COLUMNS'], items))
            made = B['write_packages'](pkg, t)
            self.assertEqual([d.name for d in made], ['e15_write_b1', 'e15_write_b2'])
            self.assertEqual((made[0] / 'TASK_WRITE.md').read_bytes(), (ROOT / 'E14_blindall/TASK_WRITE_E14.md').read_bytes())
            self.assertEqual(len(B['read_csv'](made[1] / 'items.csv')), 2)
            with self.assertRaises(SystemExit):
                B['write_packages'](pkg, t)
            for d in made:
                rows = [dict(item_id=r['item_id'], proposition='NONE' if r['item_id'] == 'G003' else r['operation'] + ': contract says a; implementation does b',
                             contract_locators='', impl_locators='', confidence='2') for r in B['read_csv'](d / 'items.csv')]
                (d / 'props_W4.csv').write_bytes(B['cb'](['item_id', 'proposition', 'contract_locators', 'impl_locators', 'confidence'], rows))
            written = B['writer_props'](t, 'W4')
            miner = {r['item_id']: 'miner ' + r['item_id'] for r in items}
            m = B['match_package'](pkg, t, miner, written)
            pairs = B['read_csv'](m / 'pairs.csv')
            self.assertEqual(len(pairs), 16); self.assertEqual(pairs[2]['proposition_B'], 'NONE'); self.assertEqual(pairs[0]['proposition_A'], 'miner G001')
            code = B['code_packages'](pkg, t, written)
            coded = [r for d in code for r in B['read_csv'](d / 'items.csv')]
            self.assertEqual(len(coded), 15); self.assertNotIn('G003', {r['item_id'] for r in coded})
            self.assertTrue(all(not r['proposition'].startswith('miner') for r in coded))
            self.assertEqual((code[0] / 'TASK_CODE.md').read_bytes(), (ROOT / 'E14_blindall/TASK_CODE.md').read_bytes())
            (code[0] / 'codes_K9.csv').write_bytes(b'item_id,divergence_kind\n')
            recode = B['code_packages'](pkg, t, written, prefix='e15_recode_b')
            self.assertEqual([d.name for d in recode], ['e15_recode_b1', 'e15_recode_b2'])
            self.assertEqual((recode[0] / 'items.csv').read_bytes(), (code[0] / 'items.csv').read_bytes())
            self.assertFalse((recode[0] / 'codes_K9.csv').exists())   # re-coders never see first-family outputs


class ScoreTests(unittest.TestCase):
    def make(self, root, n, assoc=True, acc_share=.3, seed=3, recode=False):
        rng = random.Random(seed); E = root / 'E2_labelling'; K = root / 'E15_ecosystems/key'; K.mkdir(parents=True)
        key, props, j, k = [], [], [], []
        for i in range(1, n + 1):
            iid = f'G{i:03}'; acc = rng.random() < acc_share
            spec = (rng.random() < (.12 if acc else .8)) if assoc else rng.random() < .5
            key.append(dict(item_id=iid, repo=f'r{i % 12}', ecosystem='ts' if i % 2 else 'py', contract_mode='A' if i % 3 else 'D',
                            truth_direction='BOTH' if i % 10 == 0 else 'SPEC' if spec else 'IMPL'))
            props.append(dict(item_id=iid, proposition=f'GET /x: contract says a; implementation does return status {200 + i}'))
            j.append(dict(item_id=iid, match='SAME')); k.append(dict(item_id=iid, divergence_kind='ACCIDENTAL' if acc else 'DELIBERATE'))
        cbw = B['cb']
        (K / 'e15_key.csv').write_bytes(cbw(list(key[0]), key))
        for d, name, rows in (('e15_write_b1', 'props_W4.csv', props), ('e15_match', 'match_J5.csv', j), ('e15_match', 'match_J6.csv', j),
                              ('e15_code_b1', 'codes_K9.csv', k), ('e15_code_b1', 'codes_K10.csv', k)) + \
                (((('e15_recode_b1', 'codes_K11.csv', k), ('e15_recode_b1', 'codes_K12.csv', k))) if recode else ()):
            (E / d).mkdir(parents=True, exist_ok=True); (E / d / name).write_bytes(cbw(list(rows[0]), rows))

    def run_score(self, **kw):
        with tempfile.TemporaryDirectory() as t:
            self.make(Path(t), **kw)
            buf = io.StringIO()
            import contextlib, gc, warnings
            with contextlib.redirect_stdout(buf), warnings.catch_warnings():
                warnings.simplefilter('ignore', ResourceWarning)  # E14's frozen rd() leaves files to the GC
                res = SC['score'](t); gc.collect()
            return dict(res), buf.getvalue()

    def test_primary_pass(self):
        res, text = self.run_score(n=90)
        self.assertIn('PASS', res['H-E15-1 (J5=SAME)']); self.assertIn('H-E15-2 banned-cue propositions: 0/90', text)
        self.assertNotIn('channel', text); self.assertIn('second-family re-coding: not run', text)
        self.assertIn("truth BOTH: J5=SAME 9/9", text)   # BOTH items are reported, never tested

    def test_insufficient_small(self):
        res, _ = self.run_score(n=12)
        self.assertIn('INSUFFICIENT', res['H-E15-1 (J5=SAME)'])

    def test_null_fails(self):
        res, _ = self.run_score(n=80, assoc=False, seed=5)
        self.assertIn('FAIL', res['H-E15-1 (J5=SAME)'])

    def test_optional_recoding_is_descriptive(self):
        res, text = self.run_score(n=90, recode=True)
        self.assertIn('second-family re-coding (K11/K12): 90 items; recoder kappa 1.000', text)
        self.assertIn('kappa 1.000', text.split('second-family')[1])
        self.assertIn('   descriptive: H-E15-1 population with re-coded kinds', res)
        self.assertEqual(res['H-E15-1 (J5=SAME)'], self.run_score(n=90)[0]['H-E15-1 (J5=SAME)'])   # never changes the verdict


if __name__ == '__main__':
    unittest.main(verbosity=1)
