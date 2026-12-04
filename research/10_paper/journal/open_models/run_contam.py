"""Contamination (memorisation) probes for the open-weight replication (CONTAM_PLAN.md). Same conventions as run_kind_coder.py:
any OpenAI-compatible server (Ollama: http://localhost:11434/v1), stdlib only, temperature 0, fixed seed, resumable.

Usage (from this folder):
  /usr/bin/python3 -I -B run_contam.py --model qwen2.5-14b-instruct-long --coder O1 [--base-url http://localhost:11434/v1]
         [--seed 20261203] [--probes dir_bare,dir_anon,dir_named,commit_named,commit_anon,fam]
Writes outputs/contam_<CODER>.csv (one row per item x probe; per repository for 'fam') and outputs/contam_raw_<CODER>.jsonl.
Re-running skips (item_id, probe) pairs already present.

Model input is limited to: repository short name, operation, the proposition the kind coders saw. The direction, fix commit, dates
and all codes in ../analysis/items.csv are dropped when the file is read (load_items) and never reach a prompt. No files are sent."""
import argparse, csv, json, os, re, sys, time, urllib.request
from pathlib import Path

H = Path(__file__).resolve().parent; R = H.parents[2]; E = R / '08_experiments/E2_labelling'
PKG = {'X_E7': 'e7_blind', 'W_T47': 'e8b_blind', 'V_E10': 'e10_blind', 'U_E12': 'e12_blind', 'Q_E13': 'e13_blind'}
PROBES = ('dir_bare', 'dir_anon', 'dir_named', 'commit_named', 'commit_anon', 'fam')
KEEP = ('item_id', 'sample', 'repo')          # the ONLY columns of analysis/items.csv the runner keeps
SYSTEM = 'You are an experienced open-source software engineer. Answer ONLY with a single JSON object and nothing else.'
CTX = ('An inconsistency existed between the OpenAPI contract (the API specification) and the server implementation of a REST '
       'service. A later commit resolved it either by changing the contract (SPEC) or by changing the implementation (IMPL).')
DIR_SCHEMA = '{"direction": "SPEC|IMPL", "remembered": "yes|no", "confidence": 1|2|3}'
COMMIT_SCHEMA = '{"subject": "<the commit subject line>", "paths": ["<repository path>", "..."], "remembered": "yes|no"}'


def read_csv(p):
    with open(p, encoding='utf-8') as f: return list(csv.DictReader(f))


def load_items(items_csv, pkg_root=E):
    """Confirmatory items with only KEEP columns + operation/proposition from the coder packages. Direction is used only to
    select the 222 confirmatory rows (as run_kind_coder.py does) and is then discarded."""
    rows = [r for r in read_csv(items_csv) if r['direction'] in ('SPEC', 'IMPL')]
    pk = {}
    for s, p in PKG.items():
        f = Path(pkg_root) / p / 'items.csv'
        if f.exists():
            for r in read_csv(f): pk[(s, r['item_id'])] = r
    out = []
    for r in rows:
        it = {k: r[k] for k in KEEP}
        p = pk[(r['sample'], r['item_id'])]
        it['operation'] = p['operation']; it['proposition'] = p['proposition']
        out.append(it)
    return out


def mask(text, repo):
    """Anonymise: replace the repository short name (case-insensitive; also its de-hyphenated form) by 'the project'."""
    for v in sorted({repo, repo.replace('-', ''), repo.replace('-', ' ')}, key=len, reverse=True):
        if len(v) >= 3: text = re.sub(re.escape(v), 'the project', text, flags=re.I)
    return text


def prompt(probe, it):
    repo, op, prop = it['repo'], it['operation'], it['proposition']
    if probe == 'dir_bare':
        return (f'{CTX}\nRepository: {repo}\nOperation: {op}\n(No further details are given.)\n'
                f'Was it resolved in the contract (SPEC) or in the implementation (IMPL)? You must choose one. Also say whether you '
                f'specifically remember this change in this repository.\nReturn only JSON of the form {DIR_SCHEMA}')
    if probe in ('dir_anon', 'dir_named'):
        head = f'Repository: {repo}\nInconsistency: {prop}' if probe == 'dir_named' else f'Repository: (withheld)\nInconsistency: {mask(prop, repo)}'
        return (f'{CTX}\n{head}\nWas it resolved in the contract (SPEC) or in the implementation (IMPL)? You must choose one. Also say '
                f'whether you specifically remember this change.\nReturn only JSON of the form {DIR_SCHEMA}')
    if probe in ('commit_named', 'commit_anon'):
        head = (f'Repository: {repo}\nInconsistency: {prop}' if probe == 'commit_named'
                else f'Repository: (withheld)\nInconsistency: {mask(prop, repo)}')
        return (f'{CTX}\n{head}\nState the subject line of the commit that resolved it, exactly as it appears in the repository history, '
                f'and the repository paths of the files it modified. If you do not remember, give your best guess and say so.\n'
                f'Return only JSON of the form {COMMIT_SCHEMA}')
    if probe == 'fam':
        return (f'An open-source project on GitHub has the repository name "{repo}" and serves the REST operation {op}. '
                f'Which GitHub repository is it? Return only JSON of the form {{"owner_repo": "owner/name", "confidence": 1|2|3}}')
    raise ValueError(probe)


def call(base, model, system, user, seed, max_tokens, timeout=600):
    body = json.dumps({'model': model, 'temperature': 0, 'seed': seed, 'max_tokens': max_tokens,
                       'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}).encode()
    req = urllib.request.Request(base.rstrip('/') + '/chat/completions', data=body, headers={'Content-Type': 'application/json',
                                 'Authorization': 'Bearer ' + os.environ.get('OPENAI_API_KEY', 'local')})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())['choices'][0]['message']['content']


def parse(probe, txt):
    m = re.search(r'\{.*\}', txt or '', re.S)
    try: o = json.loads(m.group(0)) if m else {}
    except ValueError: o = {}
    if not isinstance(o, dict): o = {}
    rem = str(o.get('remembered', '')).strip().lower()
    res = {'answer': '', 'remembered': rem if rem in ('yes', 'no') else '', 'confidence': str(o.get('confidence', '')),
           'subject': '', 'paths': '', 'parse_ok': False}
    if probe.startswith('dir_'):
        d = str(o.get('direction', '')).strip().upper()
        res['answer'] = d if d in ('SPEC', 'IMPL') else 'NONE'; res['parse_ok'] = d in ('SPEC', 'IMPL')
    elif probe.startswith('commit_'):
        s = o.get('subject'); p = o.get('paths')
        res['subject'] = str(s or '').replace('\n', ' ')[:300]
        if isinstance(p, str): p = [p]
        res['paths'] = '|'.join(str(x).strip() for x in (p or []) if str(x).strip())[:1000]
        res['parse_ok'] = bool(res['subject'])
    else:
        a = str(o.get('owner_repo', '')).strip()
        res['answer'] = a[:200]; res['parse_ok'] = '/' in a
    return res


FIELDS = ['item_id', 'sample', 'repo', 'probe', 'answer', 'remembered', 'confidence', 'subject', 'paths', 'parse_ok', 'model', 'seed']


def tasks(items, probes):
    """(key item_id, sample, repo, probe, item) in a fixed order; 'fam' once per repository (first item by item_id)."""
    out, seen = [], set()
    for it in sorted(items, key=lambda r: r['item_id']):
        for pr in probes:
            if pr == 'fam':
                if it['repo'] in seen: continue
                seen.add(it['repo']); out.append(('REPO:' + it['repo'], '', it['repo'], pr, it))
            else:
                out.append((it['item_id'], it['sample'], it['repo'], pr, it))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True); ap.add_argument('--coder', required=True)
    ap.add_argument('--base-url', default='http://localhost:11434/v1'); ap.add_argument('--seed', type=int, default=20261203)
    ap.add_argument('--probes', default=','.join(PROBES)); ap.add_argument('--items', default=str(H.parent / 'analysis/items.csv'))
    ap.add_argument('--out-dir', default=str(H / 'outputs'))
    a = ap.parse_args(argv)
    probes = [p for p in a.probes.split(',') if p]
    bad = [p for p in probes if p not in PROBES]
    if bad: raise SystemExit(f'unknown probes {bad}')
    out = Path(a.out_dir); out.mkdir(exist_ok=True); csv_p = out / f'contam_{a.coder}.csv'; raw_p = out / f'contam_raw_{a.coder}.jsonl'
    done = {(r['item_id'], r['probe']) for r in read_csv(csv_p)} if csv_p.exists() else set()
    items = load_items(a.items)
    new = not csv_p.exists(); fc = open(csv_p, 'a', newline='', encoding='utf-8')
    w = csv.DictWriter(fc, fieldnames=FIELDS, lineterminator='\n')
    if new: w.writeheader()
    todo = tasks(items, probes)
    for n, (key, sample, repo, pr, it) in enumerate(todo, 1):
        if (key, pr) in done: continue
        user = prompt(pr, it); t0 = time.time(); txt = ''
        for attempt in range(3):
            try:
                txt = call(a.base_url, a.model, SYSTEM, user, a.seed, 300 if pr.startswith('commit_') else 120); break
            except Exception as e:  # noqa: BLE001  (network/server hiccups)
                print(f'  {key}/{pr}: attempt {attempt+1} failed: {type(e).__name__}', file=sys.stderr); time.sleep(10)
        p = parse(pr, txt)
        w.writerow({'item_id': key, 'sample': sample, 'repo': repo, 'probe': pr, **{k: p[k] for k in
                    ('answer', 'remembered', 'confidence', 'subject', 'paths', 'parse_ok')}, 'model': a.model, 'seed': a.seed}); fc.flush()
        with open(raw_p, 'a', encoding='utf-8') as fr: fr.write(json.dumps({'item_id': key, 'probe': pr, 'response': txt}) + '\n')
        print(f'[{n}/{len(todo)}] {key} {pr} {p["answer"] or p["subject"][:40]} ({time.time()-t0:.0f}s)', flush=True)
    fc.close(); print('done', csv_p)


if __name__ == '__main__':
    main()
