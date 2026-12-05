#!/usr/bin/python3
"""E15 review: one candidate at a time, round-robin per ecosystem, private immutable records.

Run only by the miner chat P07_e15_miner (which never fills a blind role). Adapted from E7_mining/review_t50.py
(+ finalize_t50.py). Changes, all fixed before mining:
  * two ecosystems, each with its own round-robin plan, target (60 SPEC+IMPL items) and review budget (1,500);
  * a candidate whose parent mismatch is established but whose resolving patch changes BOTH surfaces is
    accepted as a BOTH item (code BOTH_CHANGED_PARENT_MISMATCH) and enters the blind pipeline; it is no
    longer folded into the BOTH_CHANGED_TO_NEW_BEHAVIOUR rejection, which now means "no parent mismatch";
  * the contract mode (D: document consumed by code; A: annotation layer or snapshot) is recorded per item;
  * every accept specification is archived under key/e15_accept_specs/.

Usage:  review_e15.py status | next ECO | screen CID | probe CID --path RE --pattern RE [--child]
        decide CID CODE --reason TEXT | accept SPEC.json | finish CID --reason TEXT | stop ECO --reason TEXT
        report | nocue-next | nocue-screen N | nocue-decide N CODE --reason TEXT
"""
import argparse
from collections import Counter
import csv
from functools import lru_cache
import hashlib
import io
import json
from pathlib import Path
import re
import runpy

HERE = Path(__file__).resolve().parent
KEY = HERE / 'key'
ROOT = HERE.parent
MINE = runpy.run_path(str(HERE / 'mine_e15.py'))
ECOSYSTEMS = MINE['ECOSYSTEMS']

TARGET = 60          # SPEC+IMPL items per ecosystem (BOTH items never count)
REVIEW_CAP = 1500    # final decisions per ecosystem; then stop after the round in progress
REPO_CAP = 10        # items per repository, all directions including BOTH
FIX_CAP = 2          # items per candidate
BOTH_CAP = 25        # packaged BOTH items per ecosystem; beyond it BOTH stays a recorded decision
REJECT_CODES = set('NOT_CONTRACT_RELATED NEW_FEATURE_OR_ENDPOINT REFACTOR_OR_RENAME GENERATED_OR_DOCS_ONLY_CHURN '
                   'BOTH_CHANGED_TO_NEW_BEHAVIOUR NO_PARENT_MISMATCH TEST_OR_CLIENT_ONLY TOO_LARGE_TO_ESTABLISH OTHER'.split())
ACCEPT_CODES = {'ACCEPT', 'BOTH_CHANGED_PARENT_MISMATCH'}
DEFERRED = {'NO_PARENT_MISMATCH', 'TOO_LARGE_TO_ESTABLISH'}
NOCUE_CODES = REJECT_CODES | {'MISMATCH_RESOLVING_SPEC', 'MISMATCH_RESOLVING_IMPL', 'MISMATCH_RESOLVING_BOTH'}


# ---------------------------------------------------------------- storage

def private_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write('\n')


def load_dir(folder):
    return [json.loads(p.read_text()) for p in sorted(folder.glob('*.json'))] if folder.is_dir() else []


@lru_cache(maxsize=1)
def sources():
    return json.loads((KEY / 'pool_e15_sources.json').read_text())


def by_id():
    return {r['candidate_id']: r for r in sources()}


def decisions():
    return load_dir(KEY / 'e15_decisions')


def items():
    return load_dir(KEY / 'e15_items')


def stops():
    return {s['ecosystem']: s for s in load_dir(KEY / 'e15_stops')}


def guard():
    freeze = json.loads((HERE / 'freeze_e15.json').read_text())
    assert freeze['before_review']
    sha = MINE['sha_file']
    assert sha(HERE / 'pool_e15.json') == freeze['pool_sha256'], 'pool changed'
    assert sha(KEY / 'pool_e15_sources.json') == freeze['source_sha256'], 'sources changed'
    assert sha(HERE / 'mine_e15.py') == freeze['code_sha256'], 'mining code changed'
    for eco in ECOSYSTEMS:
        assert sha(HERE / 'selection' / f'selected_{eco}.tsv') == freeze['selection_sha256'][eco], 'selection changed'


# ---------------------------------------------------------------- scheduling (pure)

def plan(rows, repo_order):
    """Round-robin: rank 1 of every repository in selection order, then rank 2, ..."""
    by_pair = {(r['repo'], r['rank']): r for r in rows}
    sizes = Counter(r['repo'] for r in rows)
    out = []
    for rank in range(1, max(sizes.values(), default=0) + 1):
        for repo in repo_order:
            if rank <= sizes[repo]:
                out.append(by_pair[repo, rank])
    return out


def next_candidate(plan_rows, decided_ids, eco_items, stopped=False):
    """Return (row, reason). reason in next|stopped|target|budget|exhausted."""
    if stopped:
        return None, 'stopped'
    if sum(i['truth_direction'] in ('SPEC', 'IMPL') for i in eco_items) >= TARGET:
        return None, 'target'
    counts = Counter(i['repo'] for i in eco_items)
    done = [r for r in plan_rows if r['candidate_id'] in decided_ids]
    last_round = max((r['rank'] for r in done), default=0)
    for r in plan_rows:
        if r['candidate_id'] in decided_ids or counts[r['repo']] >= REPO_CAP:
            continue
        if len(done) >= REVIEW_CAP and r['rank'] > last_round:
            return None, 'budget'
        return r, 'next'
    return None, 'exhausted'


def select_operations(rows, slots):
    """T50 rule: byte order of the operation string only; direction is never read."""
    ordered = sorted(rows, key=lambda r: r['operation'].encode('utf-8'))
    assert len({r['operation'] for r in rows}) == len(rows)
    keep = ordered[:min(FIX_CAP, slots)]
    return keep, ordered[FIX_CAP:], ordered[min(FIX_CAP, slots):FIX_CAP]


def apply_both_cap(keep, eco_items):
    """Packaged BOTH items are capped per ecosystem; the decision itself is always recorded."""
    room = BOTH_CAP - sum(i['truth_direction'] == 'BOTH' for i in eco_items)
    kept, capped = [], []
    for r in keep:
        if r['truth_direction'] == 'BOTH':
            if room > 0:
                kept.append(r); room -= 1
            else:
                capped.append(r)
        else:
            kept.append(r)
    return kept, capped


def decision_code(kept, capped_both):
    if {r['truth_direction'] for r in kept} & {'SPEC', 'IMPL'}:
        return 'ACCEPT'
    assert kept or capped_both
    return 'BOTH_CHANGED_PARENT_MISMATCH'


def proposition(operation, x, y):
    return operation + ': contract says ' + x + '; implementation does ' + y


def item_id(candidate_id, operation):
    return 'N15_' + candidate_id + '_' + hashlib.sha256(operation.encode()).hexdigest()[:12]


def check_reason(reason):
    assert reason and reason.strip() and len(reason.split()) <= 25, 'Reason must be 1-25 words'


def funnel(decs, its, capped):
    out = {}
    for eco in ECOSYSTEMS:
        d = [x for x in decs if x['ecosystem'] == eco]; i = [x for x in its if x['ecosystem'] == eco]
        out[eco] = dict(reviewed=len(d), reason_codes=dict(sorted(Counter(x['reason_code'] for x in d).items())),
                        items=len(i), directions=dict(sorted(Counter(x['truth_direction'] for x in i).items())),
                        contract_modes=dict(sorted(Counter(x['contract_mode'] for x in i).items())),
                        frameworks=dict(sorted(Counter(x.get('framework', '') for x in i).items())),
                        capped=dict(sorted(Counter(c['reason_code'] for c in capped if c['ecosystem'] == eco).items())))
    return out


# ---------------------------------------------------------------- state-bound helpers

def repo_order(eco):
    return [m['clone_name'] for m in MINE['selected'](eco)]


def current(eco):
    rows = [r for r in sources() if r['ecosystem'] == eco]
    decided = {d['candidate_id'] for d in decisions()}
    eco_items = [i for i in items() if i['ecosystem'] == eco]
    return next_candidate(plan(rows, repo_order(eco)), decided, eco_items, eco in stops())


def require_current(row):
    got, _ = current(row['ecosystem'])
    assert got and got['candidate_id'] == row['candidate_id'], 'Candidate is not the one under final decision'


def record_preview(row, action):
    folder = KEY / 'e15_previews'; folder.mkdir(parents=True, exist_ok=True)
    paths = list(folder.glob('*.json'))
    opened = {p.stem.split('_', 1)[1] for p in paths}
    done = {d['candidate_id'] for d in decisions()}
    assert opened - done <= {row['candidate_id']}, 'Another candidate is open without a final decision'
    private_json(folder / (str(len(paths) + 1).zfill(6) + '_' + row['candidate_id'] + '.json'),
                 dict(sequence=len(paths) + 1, candidate_id=row['candidate_id'], ecosystem=row['ecosystem'],
                      repo=row['repo'], rank=row['rank'], action=action, final_decisions_before=len(done)))


@lru_cache(maxsize=1)
def e6():
    # Privacy redaction of the earlier rounds (side-effect-free module); loaded only when a patch is shown.
    return runpy.run_path(str(ROOT / 'E6_realfix/build_e6_blind.py'))


def safe(text):
    """E7_mining/mine.py safe(): attribution lines, then the E6 secret/privacy redaction."""
    cleaned = []
    for line in text.splitlines(keepends=True):
        line = re.sub(r'(?i)\b(?:signed-off|co-authored|reviewed|acked|tested|reported|suggested|approved|contributed)-by\s*:.*', '[REDACTED attribution]', line)
        prefix = line[:1] if line[:1] in {'+', '-', ' '} else ''
        if re.search(r'(?i)@author|\bcopyright\b|\blicensed to\b|\b(?:author|committer)\s*:|\bcreated by\b|\bthanks to\b', line[len(prefix):]):
            cleaned.append(prefix + '[REDACTED attribution]\n')
        else:
            cleaned.append(line)
    return e6()['redact'](''.join(cleaned).encode()).decode()


def display(text):
    """Display filter of review_t50.py: secrets, history literals and dates are never shown."""
    text = safe(text)
    text = '\n'.join('<redacted sensitive line>' if re.search(r'(?i)secret|password|passwd|token|credential|private.?key|encoding', line) else line for line in text.splitlines())
    text = re.sub(r'''(["'])[A-Za-z0-9+/=]{32,}\1''', '"<redacted>"', text)
    text = re.sub(r'\b[0-9a-f]{7,64}\b', '[history]', text, flags=re.I)
    text = re.sub(r'\b\d{4}-\d{2}-\d{2}\b', '[date]', text)
    text = re.sub(r'(?<![\w/])[A-Za-z0-9+_=-]{40,}(?![\w/])', '<redacted>', text)
    return text


@lru_cache(maxsize=None)
def git(repo):
    return MINE['GitRO'](MINE['UPSTREAM'] / (repo + '.git'))


def evidence(row):
    require_current(row); record_preview(row, 'patch')
    path = KEY / 'e15_evidence' / (row['candidate_id'] + '.diff')
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        text = safe(git(row['repo']).run('diff', '--no-ext-diff', '--no-textconv', '--unified=3', row['parent_commit'], row['fix_commit']).decode('utf-8', 'replace'))
        with path.open('x') as f:
            f.write(text)
    return path, path.read_text()


def screen(cid, limit=12, max_paths=6):
    row = by_id()[cid]; _, text = evidence(row)
    title = re.sub(r'(?<!\w)@[\w.-]+', '[attribution]', display(row['message_excerpt']))
    print(f"{row['ecosystem']} {row['repo']} rank {row['rank']} [{len(text.splitlines())} lines] {title}")
    shown = 0
    for chunk in text.split('diff --git ')[1:]:
        path = chunk.splitlines()[0].split(' b/')[-1]
        if MINE['excluded'](path) or not (MINE['production'](path, row['ecosystem']) or path in row['surface_paths']):
            continue
        shown += 1
        if shown > max_paths:
            print('  [additional paths saved privately]'); break
        print(' ', path, row['path_roles'].get(path, []))
        delta = [l for l in chunk.splitlines()[1:] if l.startswith(('+', '-')) and not l.startswith(('+++', '---')) and l[1:].strip()]
        for line in delta[:limit]:
            print('   ' + display(line)[:350])
        if len(delta) > limit:
            print(f'   [{len(delta) - limit} additional lines saved privately]')


def probe(cid, path_pattern, pattern, child=False, context=4, limit=180):
    row = by_id()[cid]; require_current(row); record_preview(row, 'child probe' if child else 'parent probe')
    rev = row['fix_commit'] if child else row['parent_commit']; count = 0
    for path in git(row['repo']).ls_tree(rev):
        if MINE['excluded'](path) or not re.search(path_pattern, path):
            continue
        lines = safe(git(row['repo']).run('show', rev + ':' + path).decode('utf-8', 'replace')).splitlines()
        hits = [i for i, l in enumerate(lines) if re.search(pattern, l)]
        nums = sorted({j for i in hits for j in range(max(0, i - context), min(len(lines), i + context + 1))})
        if nums:
            print('PATH', path)
        for j in nums[:limit - count]:
            print(str(j + 1) + ': ' + display(lines[j])[:600])
        count += min(len(nums), limit - count)
        if count >= limit:
            print('[bounded view]'); break


def decide(cid, code, reason, _final=False):
    assert code in REJECT_CODES or _final and code in ACCEPT_CODES, 'Accept codes are written only by finish'
    check_reason(reason)
    row = by_id()[cid]
    path, text = evidence(row)
    status = 'accepted' if code == 'ACCEPT' else 'accepted_both' if code == 'BOTH_CHANGED_PARENT_MISMATCH' else 'deferred' if code in DEFERRED else 'rejected'
    private_json(KEY / 'e15_decisions' / (cid + '.json'), dict(
        candidate_id=cid, ecosystem=row['ecosystem'], repo=row['repo'], rank=row['rank'],
        review_status=status, reason_code=code, reason=reason, review_evidence=str(path.relative_to(HERE)),
        patch_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), patch_lines=len(text.splitlines())))


@lru_cache(maxsize=1)
def SEL():
    return runpy.run_path(str(HERE / 'select_repos.py'))


def parent_licence(row):
    tree = git(row['repo']).ls_tree(row['parent_commit'])
    paths = [p for p in tree if '/' not in p and re.fullmatch(r'(?:LICEN[CS]E|COPYING)(?:\.[\w.-]+)?', p, re.I)]
    records = []
    for p in sorted(paths):
        raw = git(row['repo']).run('show', row['parent_commit'] + ':' + p)
        records.append(dict(path=p, sha256=hashlib.sha256(raw).hexdigest(), licence_class=SEL()['licence_class'](raw.decode('utf-8', 'replace'))))
    classes = {r['licence_class'] for r in records}
    result = 'RESTRICTIVE' if 'RESTRICTIVE' in classes else next((r['licence_class'] for r in records if r['licence_class'] != 'UNKNOWN'), 'UNKNOWN')
    target = KEY / 'e15_licences' / (row['candidate_id'] + '.json')
    record = dict(candidate_id=row['candidate_id'], parent_commit=row['parent_commit'], licence_at_parent=result, files=records)
    if target.exists():
        assert json.loads(target.read_text()) == record
    else:
        private_json(target, record)
    return result


SPEC_KEYS = {'candidate_id', 'operation', 'x', 'y', 'direction', 'contract_kind', 'family', 'contract', 'implementation', 'route', 'helpers', 'confidence'}


def check_spec(spec):
    assert set(spec) <= SPEC_KEYS and {'candidate_id', 'operation', 'x', 'y', 'direction', 'contract_kind', 'family', 'contract', 'implementation'} <= set(spec), 'Bad accept specification keys'
    assert spec['direction'] in {'SPEC', 'IMPL', 'BOTH'}
    assert re.fullmatch(r'(?:GET|PUT|POST|PATCH|DELETE|HEAD|OPTIONS) /\S*', spec['operation']), 'operation must be "<METHOD> <path>"'
    assert int(spec.get('confidence', 3)) in (1, 2, 3)


def accept(spec):
    """Stage one valid operation of the current candidate. spec: dict with candidate_id, operation, x, y,
    direction (SPEC|IMPL|BOTH), contract_kind, family, contract/implementation/route: [[suffix, regex], ...],
    helpers: [suffix, ...], confidence (1-3)."""
    check_spec(spec)
    row = dict(by_id()[spec['candidate_id']]); require_current(row)
    licence = parent_licence(row)
    if licence in {'RESTRICTIVE', 'UNKNOWN'}:
        decide(row['candidate_id'], 'OTHER', 'LICENCE: ' + ('restrictive parent licence.' if licence == 'RESTRICTIVE' else 'open-source parent licence not established.'))
        raise SystemExit('Parent licence gate rejected the candidate; final decision recorded.')
    record_preview(row, 'exact-parent acceptance evidence')
    g = git(row['repo']); tree = g.ls_tree(row['parent_commit']); checks = {}; excerpts = {}
    for role in ('contract', 'implementation', 'route'):
        checks[role] = []
        for suffix, pattern in spec.get(role, []):
            paths = [p for p in tree if p.endswith(suffix)]
            assert len(paths) == 1, ('ambiguous or missing path', suffix)
            lines = safe(g.run('show', row['parent_commit'] + ':' + paths[0]).decode('utf-8', 'replace')).splitlines()
            hits = [i for i, l in enumerate(lines, 1) if re.search(pattern, l)]
            assert hits, ('missing parent selector', suffix)
            checks[role] += [row['parent_commit'] + ':' + paths[0] + ':' + str(i) for i in hits]
            excerpts[paths[0]] = dict(parent_lines=hits, parent_numbered_excerpt='\n'.join(f'{i}: {l}' for i, l in enumerate(lines, 1) if any(abs(i - h) <= 5 for h in hits)))
    assert checks['contract'] and checks['implementation'], 'Contract and implementation locators are required'
    helpers = []
    for suffix in spec.get('helpers', []):
        matches = [p for p in tree if p.endswith(suffix)]; assert len(matches) == 1; helpers += matches
    mode, roots = MINE['contract_mode_at'](g, row['parent_commit'], row['ecosystem'])
    path, _ = evidence(row)
    staged = load_dir(KEY / 'e15_valid' / row['candidate_id'])
    identity = (row['repo'], spec['operation'], spec['family'])
    assert identity not in {(r['repo'], r['operation'], r['fix_family']) for r in items() + staged}, 'Duplicate repo/operation/family'
    out = dict(row, item_id=item_id(row['candidate_id'], spec['operation']), set='new', source_task='E15',
               operation=spec['operation'], proposition=proposition(spec['operation'], spec['x'], spec['y']),
               truth_direction=spec['direction'], confidence=int(spec.get('confidence', 3)), contract_kind=spec['contract_kind'],
               mismatch_type=spec['family'].split('.')[0], fix_family=spec['family'],
               proposition_check=json.dumps(checks, separators=(',', ':')), helper_paths=helpers,
               evidence=json.dumps(dict(parent=excerpts, patch=str(path.relative_to(HERE)), patch_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                        gate='Explicit static parent comparison and resolving patch; no runtime execution.'), ensure_ascii=False),
               contract_mode=mode, contract_roots_at_parent=roots, licence_at_parent=licence,
               inference_notes='⚠️ Dispatch, validation and serialization inferred statically; no upstream execution.')
    private_json(KEY / 'e15_accept_specs' / row['candidate_id'] / (out['item_id'] + '.json'), spec)
    private_json(KEY / 'e15_valid' / row['candidate_id'] / (out['item_id'] + '.json'), out)
    return out


def finish(cid, reason):
    row = by_id()[cid]; require_current(row); check_reason(reason)
    valid = load_dir(KEY / 'e15_valid' / cid); assert valid, 'No staged operation'
    eco_items = [i for i in items() if i['ecosystem'] == row['ecosystem']]
    slots = REPO_CAP - sum(i['repo'] == row['repo'] for i in eco_items)
    keep, fix_cap, repo_cap = select_operations(valid, slots)
    kept, both_cap = apply_both_cap(keep, eco_items)
    # ED5 (2026-12-05): record the final decision BEFORE writing items. Writing first could bring the repository to REPO_CAP,
    # after which require_current() (called again inside decide -> evidence) no longer sees this candidate as current.
    decide(cid, decision_code(kept, both_cap), reason, _final=True)
    for r in kept:
        private_json(KEY / 'e15_items' / (r['item_id'] + '.json'), r)
    for code, group in (('FIX_CAP', fix_cap), ('REPO_CAP', repo_cap), ('BOTH_CAP', both_cap)):
        for r in group:
            private_json(KEY / 'e15_capped' / (r['item_id'] + '.json'), dict(r, review_status='accepted_capped', reason_code=code,
                         reason='Valid operation excluded by a direction-neutral cap.' if code != 'BOTH_CAP' else 'BOTH item recorded; ecosystem BOTH package cap reached.'))
    return len(kept), len(fix_cap) + len(repo_cap), len(both_cap)


def stop(eco, reason):
    row, _ = current(eco)
    done = [d for d in decisions() if d['ecosystem'] == eco]
    assert done and (row is None or row['rank'] > max(d['rank'] for d in done)), 'A budget stop must finish the current round'
    private_json(KEY / 'e15_stops' / f'{eco}.json', dict(ecosystem=eco, reason=reason, completed_round=max(d['rank'] for d in done), final_decisions=len(done)))


def report():
    guard()
    decs, its, capped = decisions(), items(), load_dir(KEY / 'e15_capped')
    nocue = load_dir(KEY / 'e15_nocue_decisions')
    summary = dict(funnel=funnel(decs, its, capped), stops={e: s['reason'] for e, s in stops().items()},
                   status={e: current(e)[1] for e in ECOSYSTEMS},
                   nocue_audit={e: dict(sorted(Counter(d['reason_code'] for d in nocue if d['ecosystem'] == e).items())) for e in ECOSYSTEMS})
    yields = []
    for eco in ECOSYSTEMS:
        for repo in repo_order(eco):
            d = [x for x in decs if x['repo'] == repo]
            yields.append(dict(ecosystem=eco, repo=repo, pool=sum(r['repo'] == repo for r in sources()),
                               reviewed=len(d), accepted_candidates=sum(x['reason_code'] in ACCEPT_CODES for x in d),
                               items=sum(i['repo'] == repo for i in its), last_reviewed_rank=max((x['rank'] for x in d), default=0)))
    private_json(HERE / 'summary_e15.json', summary)
    buf = io.StringIO(); w = csv.DictWriter(buf, list(yields[0]), lineterminator='\n'); w.writeheader(); w.writerows(yields)
    with (HERE / 'yield_e15.csv').open('x') as f:
        f.write(buf.getvalue())
    print(json.dumps(summary, indent=1))


# ---------------------------------------------------------------- no-cue audit sample (descriptive)

def nocue_rows():
    return json.loads((KEY / 'nocue_sample_e15.json').read_text())


def nocue_next():
    done = {d['index'] for d in load_dir(KEY / 'e15_nocue_decisions')}
    return next((i for i in range(len(nocue_rows())) if i not in done), None)


def nocue_screen(n, limit=12):
    assert n == nocue_next(), 'Only the next sample row may be opened'
    r = nocue_rows()[n]
    text = safe(git(r['repo']).run('diff', '--no-ext-diff', '--no-textconv', '--unified=3', r['parent_commit'], r['fix_commit']).decode('utf-8', 'replace'))
    print(r['ecosystem'], r['repo'], display(r['message_excerpt']))
    for chunk in text.split('diff --git ')[1:][:6]:
        print(' ', chunk.splitlines()[0].split(' b/')[-1])
        for line in [l for l in chunk.splitlines()[1:] if l.startswith(('+', '-')) and not l.startswith(('+++', '---'))][:limit]:
            print('   ' + display(line)[:350])


def nocue_decide(n, code, reason):
    assert n == nocue_next() and code in NOCUE_CODES
    check_reason(reason)
    private_json(KEY / 'e15_nocue_decisions' / f'{n:04}.json', dict(index=n, reason_code=code, reason=reason, **{k: nocue_rows()[n][k] for k in ('ecosystem', 'repo')}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['status', 'next', 'screen', 'probe', 'decide', 'accept', 'finish', 'stop', 'report', 'nocue-next', 'nocue-screen', 'nocue-decide'])
    ap.add_argument('args', nargs='*')
    ap.add_argument('--reason'); ap.add_argument('--path'); ap.add_argument('--pattern'); ap.add_argument('--child', action='store_true')
    a = ap.parse_args()
    guard()
    if a.action == 'status':
        print(json.dumps({e: current(e)[1] for e in ECOSYSTEMS}))
    elif a.action == 'next':
        row, reason = current(a.args[0])
        print(json.dumps(dict(reason=reason, candidate_id=row and row['candidate_id'], repo=row and row['repo'], rank=row and row['rank'])))
    elif a.action == 'screen':
        screen(a.args[0])
    elif a.action == 'probe':
        probe(a.args[0], a.path, a.pattern, a.child)
    elif a.action == 'decide':
        decide(a.args[0], a.args[1], a.reason)
    elif a.action == 'accept':
        print(json.dumps({k: v for k, v in accept(json.loads(Path(a.args[0]).read_text())).items() if k in ('item_id', 'operation', 'contract_mode')}))
    elif a.action == 'finish':
        print(json.dumps(dict(zip(('kept', 'fix_or_repo_capped', 'both_capped'), finish(a.args[0], a.reason)))))
    elif a.action == 'stop':
        stop(a.args[0], a.reason)
    elif a.action == 'report':
        report()
    elif a.action == 'nocue-next':
        print(nocue_next())
    elif a.action == 'nocue-screen':
        nocue_screen(int(a.args[0]))
    else:
        nocue_decide(int(a.args[0]), a.args[1], a.reason)


if __name__ == '__main__':
    main()
