"""Synthetic-fixture tests for score_contam.py and run_contam.py (no network, no real items).
Run: /usr/bin/python3 -I -B test_score_contam.py"""
import contextlib, csv, io, json, random, re, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # -I drops the script directory from sys.path
import score_contam as S  # noqa: E402
import run_contam as RC  # noqa: E402


def wcsv(p, rows, fields=None):
    fields = fields or list(rows[0])
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n'); w.writeheader(); w.writerows(rows)


class Units(unittest.TestCase):
    def test_tokens_f1(self):
        self.assertEqual(S.tokens('Fix: mark expectedHash as REQUIRED (#123)'), ['mark', 'expectedhash', 'required', '123'])
        self.assertEqual(S.f1('mark expectedHash required', 'Mark expectedHash as required'), 1.0)
        self.assertEqual(S.f1('', 'x'), 0.0); self.assertEqual(S.f1('alpha', 'beta'), 0.0)
        self.assertAlmostEqual(S.f1('a1 b1', 'a1 c1'), 0.5)

    def test_binom_fisher(self):
        self.assertAlmostEqual(S.binom_sf(0, 10, .3), 1.0)
        self.assertAlmostEqual(S.binom_sf(8, 10, .5), 56 / 1024)
        self.assertAlmostEqual(S.fisher_one_sided(3, 3, 0, 3), 0.05)   # 1 / C(6,3)

    def test_signflip(self):
        self.assertLess(S.signflip_p([0.5] * 20, B=2000), 0.01)
        self.assertGreater(S.signflip_p([0.5, -0.5] * 10, B=2000), 0.3)

    def test_within_cluster_perm(self):
        ids = [f'i{k}' for k in range(40)]; truth = {i: 'SPEC' if k % 2 else 'IMPL' for k, i in enumerate(ids)}
        cl = {i: f'r{k % 4}' if k < 20 else f'r{(k % 4) + 4}' for k, i in enumerate(ids)}
        self.assertLess(S.within_cluster_perm_p(dict(truth), truth, {i: 'r' for i in ids}, B=2000), 0.01)
        # a coder that only knows each cluster's majority carries no item-level information
        maj = {}
        for i in ids: maj.setdefault(cl[i], []).append(truth[i])
        g = {i: max(set(maj[cl[i]]), key=maj[cl[i]].count) for i in ids}
        self.assertGreater(S.within_cluster_perm_p(g, truth, cl, B=2000), 0.2)

    def test_kind_test(self):
        ids = [f'i{k}' for k in range(40)]
        kind = {i: 'DELIBERATE' if k < 20 else 'ACCIDENTAL' for k, i in enumerate(ids)}
        T = {i: 'SPEC' if k < 18 or k >= 37 else 'IMPL' for k, i in enumerate(ids)}
        cl = {i: f'r{k % 8}' for k, i in enumerate(ids)}
        self.assertEqual(S.kind_test(ids, kind, T, cl)[1], 'PASS')
        self.assertEqual(S.kind_test(ids[:15], kind, T, cl)[1], 'INSUFFICIENT')
        T2 = {i: 'SPEC' if k % 2 else 'IMPL' for k, i in enumerate(ids)}
        self.assertEqual(S.kind_test(ids, kind, T2, cl)[1], 'FAIL')

    def test_release(self):
        self.assertEqual(S.release_of('qwen2.5-14b-instruct-long', {}), '2024-09-19')
        self.assertEqual(S.release_of('llama3.1-8b-instruct-long', {}), '2024-07-23')
        self.assertEqual(S.release_of('gemma2-27b-long', {}), '2024-06-27')
        self.assertIsNone(S.release_of('mistral-small-long', {}))
        self.assertEqual(S.release_of('mistral-small-long', {'mistral-small': '2025-01-30'}), '2025-01-30')


def fixture(tmp, n=60, nrepo=6):
    """Synthetic items: kind strongly predicts direction; half the fixes are 'old' (2023), half 'new' (2025)."""
    rng = random.Random(3); items, meta, pk, codes = [], [], [], []
    for k in range(n):
        iid = f'X{k:02d}'; repo = f'proj{k % nrepo}'; sha = f'{k:040x}'
        delib = k % 2 == 0; spec = (rng.random() < .85) if delib else (rng.random() < .15)
        items.append({'sample': 'X_E7', 'item_id': iid, 'repo': repo, 'cluster': '', 'fix_commit': sha,
                      'direction': 'SPEC' if spec else 'IMPL', 'gpt_kind': 'DELIBERATE' if delib else 'ACCIDENTAL',
                      'claude_kind': '', 'proposition': f'GET /v1/thing{k}: contract says A; implementation does B in {repo}'})
        meta.append({'fix_commit': sha, 'owner_repo': f'org/{repo}', 'commit_date': '2023-05-01T10:00:00Z' if k < n // 2 else '2025-03-01T10:00:00Z',
                     'subject': f'Correct widget{k} schema for gadget{k} endpoint', 'changed_files': f'src/api/widget{k}.yaml'})
        pk.append({'item_id': iid, 'repo': repo, 'operation': f'GET /v1/thing{k}', 'proposition': items[-1]['proposition']})
        codes.append({'item_id': iid, 'divergence_kind': items[-1]['gpt_kind'], 'model': 'qwen2.5-14b-instruct-long'})
    items.append({**items[0], 'item_id': 'X99', 'direction': 'BOTH'})   # non-confirmatory row must be ignored
    wcsv(tmp / 'items.csv', items); wcsv(tmp / 'meta.csv', meta)
    (tmp / 'pkg/e7_blind').mkdir(parents=True); wcsv(tmp / 'pkg/e7_blind/items.csv', pk)
    out = tmp / 'outputs'; out.mkdir()
    wcsv(out / 'codes_K1.csv', codes); wcsv(out / 'codes_K2.csv', [{**c, 'model': 'llama3.1-8b-instruct-long'} for c in codes])
    return items[:-1], meta, out


def contam_rows(items, meta, model, knows):
    rows = []
    for it, m in zip(items, meta):
        base = {'item_id': it['item_id'], 'sample': 'X_E7', 'repo': it['repo'], 'remembered': 'yes' if knows else 'no',
                'confidence': '2', 'subject': '', 'paths': '', 'parse_ok': 'True', 'model': model, 'seed': '1'}
        truth = it['direction']
        rows.append({**base, 'probe': 'dir_bare', 'answer': truth if knows else 'SPEC'})
        rows.append({**base, 'probe': 'dir_anon', 'answer': 'SPEC'})
        rows.append({**base, 'probe': 'dir_named', 'answer': truth if knows else 'SPEC'})
        rows.append({**base, 'probe': 'commit_named', 'answer': '', 'subject': m['subject'] if knows else 'Fix OpenAPI spec mismatch',
                     'paths': m['changed_files'] if knows else 'openapi.yaml'})
        rows.append({**base, 'probe': 'commit_anon', 'answer': '', 'subject': 'Fix OpenAPI spec mismatch', 'paths': 'openapi.yaml'})
    for r in sorted({it['repo'] for it in items}):
        rows.append({'item_id': 'REPO:' + r, 'sample': '', 'repo': r, 'probe': 'fam', 'answer': f'org/{r}' if knows else 'x/y',
                     'remembered': '', 'confidence': '2', 'subject': '', 'paths': '', 'parse_ok': 'True', 'model': model, 'seed': '1'})
    return rows


class EndToEnd(unittest.TestCase):
    def run_score(self, tmp, out, extra=()):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            S.main(['--coders', 'C1', 'C2', '--items', str(tmp / 'items.csv'), '--out-dir', str(out), *extra])
        return buf.getvalue()

    def test_memoriser_vs_ignorant(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d); items, meta, out = fixture(tmp)
            wcsv(out / 'contam_C1.csv', contam_rows(items, meta, 'qwen2.5-14b-instruct-long', True))
            wcsv(out / 'contam_C2.csv', contam_rows(items, meta, 'llama3.1-8b-instruct-long', False))
            txt = self.run_score(tmp, out, ['--meta', str(tmp / 'meta.csv'), '--kinds', 'K1', 'K2'])
            c1, c2 = txt.split('== coder C2')[0].split('== coder C1')[1], txt.split('== coder C2')[1].split('CONTAMINATION')[0]
            for h in ('H-C1', 'H-C2', 'H-C3'):
                self.assertIn('SIGNAL', [l for l in c1.splitlines() if h in l][0].replace('no signal', ''))
                self.assertIn('no signal', [l for l in c2.splitlines() if h in l][0])
            self.assertIn('CONTAMINATION SIGNAL (any of H-C1..H-C3, any coder, uncorrected by design): YES: H-C1 C1, H-C2 C1, H-C3 C1', txt)
            self.assertIn('S-post = fix committed after 2024-09-19', txt)
            post = [l for l in txt.splitlines() if 'S-post (primary)' in l][0]
            self.assertIn('(n=30)', post); self.assertTrue(post.endswith('PASS'))
            self.assertIn('fam: owner/name identified for 6/6', c1); self.assertIn('fam: owner/name identified for 0/6', c2)
            self.assertIn('items 60;', txt)                        # BOTH row ignored

    def test_no_meta_and_incomplete(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d); items, meta, out = fixture(tmp)
            wcsv(out / 'contam_C1.csv', contam_rows(items, meta, 'qwen2.5-14b-instruct-long', False))
            wcsv(out / 'contam_C2.csv', contam_rows(items, meta, 'llama3.1-8b-instruct-long', False))
            txt = self.run_score(tmp, out, ['--meta', str(tmp / 'absent.csv')])
            self.assertIn('NOT EVALUATED', txt); self.assertIn('CONTAMINATION SIGNAL (any of H-C1..H-C3, any coder, uncorrected by design): none', txt)
            self.assertNotIn('S-post (primary)', txt)
            wcsv(out / 'contam_C2.csv', contam_rows(items, meta, 'llama3.1-8b-instruct-long', False)[:-20])
            with self.assertRaises(SystemExit): self.run_score(tmp, out, ['--meta', str(tmp / 'absent.csv')])


class Runner(unittest.TestCase):
    def test_inputs_never_carry_direction_or_fix(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d); items, meta, out = fixture(tmp)
            loaded = RC.load_items(tmp / 'items.csv', tmp / 'pkg')
            self.assertEqual(len(loaded), 60)
            for it in loaded:
                self.assertEqual(set(it), {'item_id', 'sample', 'repo', 'operation', 'proposition'})
            sent = []
            def fake(base, model, system, user, seed, max_tokens, timeout=600):
                sent.append(user)
                return json.dumps({'direction': 'IMPL', 'remembered': 'no', 'confidence': 1, 'subject': 's', 'paths': ['p'], 'owner_repo': 'a/b'})
            orig_call, orig_load = RC.call, RC.load_items
            RC.call = fake; RC.load_items = lambda p: orig_load(p, tmp / 'pkg')
            try:
                argv = ['--model', 'm', '--coder', 'T', '--items', str(tmp / 'items.csv'), '--out-dir', str(out)]
                with contextlib.redirect_stdout(io.StringIO()): RC.main(argv)
                n1 = len(sent)
                with contextlib.redirect_stdout(io.StringIO()): RC.main(argv)   # resume: nothing new
            finally:
                RC.call, RC.load_items = orig_call, orig_load
            self.assertEqual(n1, 60 * 5 + 6); self.assertEqual(len(sent), n1)
            rows = S.read_csv(out / 'contam_T.csv'); self.assertEqual(len(rows), n1)
            shas = {m['fix_commit'] for m in meta}
            for u in sent:
                self.assertFalse(any(s in u for s in shas)); self.assertNotIn('DELIBERATE', u); self.assertNotIn('ACCIDENTAL', u)
                self.assertNotIn('Correct widget', u)            # fix subjects never reach the model
            anon = [u for u in sent if 'Repository: (withheld)' in u]
            self.assertEqual(len(anon), 120); self.assertFalse(any(re.search(r'proj\d', u) for u in anon))

    def test_parse(self):
        self.assertEqual(RC.parse('dir_bare', 'blah {"direction": "spec", "remembered": "No"} x')['answer'], 'SPEC')
        self.assertFalse(RC.parse('dir_bare', 'no json')['parse_ok'])
        p = RC.parse('commit_named', '{"subject": "Fix it", "paths": "a/b.java"}'); self.assertEqual(p['paths'], 'a/b.java')
        self.assertTrue(RC.parse('fam', '{"owner_repo": "org/x"}')['parse_ok'])
        self.assertEqual(RC.mask('Keycloak-Server route in keycloakserver', 'keycloak-server'), 'the project route in the project')


if __name__ == '__main__':
    unittest.main(verbosity=1)
