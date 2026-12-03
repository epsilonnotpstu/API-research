"""Open-weight LLM kind coder (journal extension, OM_PLAN.md). Runs on the GPU workstation against any OpenAI-compatible server
(vLLM: `vllm serve <model>`; Ollama: `ollama serve`, base URL http://localhost:11434/v1). Stdlib only; resumable; deterministic
decoding (temperature 0, fixed seed). Uses the SAME task text and material the proprietary coders saw (TASK_CODE.md divergence_kind
and contract_specificity sections; the proposition; the item's contract/ and impl/ files).

Usage (from this folder):
  /usr/bin/python3 -I -B run_kind_coder.py --model qwen2.5:72b-instruct --coder O1 [--base-url http://localhost:11434/v1]
         [--ctx-chars 60000] [--prompt-variant a|b]
Writes outputs/codes_<CODER>.csv (item_id, sample, divergence_kind, contract_specificity, confidence, rationale, model, variant) and
outputs/raw_<CODER>.jsonl (full responses). Re-running skips items already coded.
Items: the 222 confirmatory items in ../analysis/items.csv (direction SPEC/IMPL). The coder never sees directions or other codes."""
import argparse, csv, json, os, re, sys, time, urllib.request
from pathlib import Path

H = Path(__file__).resolve().parent; R = H.parents[2]; E = R / '08_experiments/E2_labelling'
PKG = {'X_E7': 'e7_blind', 'W_T47': 'e8b_blind', 'V_E10': 'e10_blind', 'U_E12': 'e12_blind', 'Q_E13': 'e13_blind'}
TASK = (E / 'e13_blind/TASK_CODE.md').read_text(encoding='utf-8')
INSTR = TASK[TASK.index('## What you code'):TASK.index('## Output')]
SYS_A = ('You are a careful software engineer coding REST API contract/implementation disagreements. Follow the coding instructions exactly. '
         'Judge only from the provided files. Answer ONLY with a JSON object.')
SYS_B = ('You are an expert reviewer of REST services. Read the instructions, inspect the given contract and implementation files, and classify '
         'the disagreement. Do not decide which side is right. Reply with a single JSON object and nothing else.')
SCHEMA = ('{"divergence_kind": "DELIBERATE|ACCIDENTAL|UNCLEAR", "contract_specificity": "SPECIFIC|GENERIC|UNCLEAR", '
          '"confidence": 1|2|3, "impl_locator": "file:line", "rationale": "<= 40 words"}')


def files_text(d, budget):
    parts, used = [], 0
    for sub in ('contract', 'impl'):
        for f in sorted((d / sub).rglob('*')):
            if not f.is_file(): continue
            t = f.read_text(encoding='utf-8', errors='replace')
            lines = t.splitlines(); numbered = '\n'.join(f'{n+1}: {l}' for n, l in enumerate(lines))
            block = f'\n=== {sub}/{f.relative_to(d / sub)} ===\n{numbered}\n'
            if used + len(block) > budget:
                block = block[:max(0, budget - used)] + '\n[... truncated ...]\n'
            parts.append(block); used += len(block)
            if used >= budget: return ''.join(parts)
    return ''.join(parts)


def call(base, model, system, user, seed, timeout=900):
    body = json.dumps({'model': model, 'temperature': 0, 'seed': seed, 'max_tokens': 600,
                       'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}).encode()
    req = urllib.request.Request(base.rstrip('/') + '/chat/completions', data=body, headers={'Content-Type': 'application/json',
                                 'Authorization': 'Bearer ' + os.environ.get('OPENAI_API_KEY', 'local')})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())['choices'][0]['message']['content']


def parse(txt):
    m = re.search(r'\{.*\}', txt, re.S)
    try: o = json.loads(m.group(0)) if m else {}
    except ValueError: o = {}
    k = str(o.get('divergence_kind', '')).upper(); s = str(o.get('contract_specificity', '')).upper()
    return {'divergence_kind': k if k in ('DELIBERATE', 'ACCIDENTAL', 'UNCLEAR') else 'UNCLEAR',
            'contract_specificity': s if s in ('SPECIFIC', 'GENERIC', 'UNCLEAR') else 'UNCLEAR',
            'confidence': str(o.get('confidence', '')), 'rationale': str(o.get('rationale', ''))[:300].replace('\n', ' '),
            'parse_ok': bool(m and k in ('DELIBERATE', 'ACCIDENTAL', 'UNCLEAR'))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True); ap.add_argument('--coder', required=True)
    ap.add_argument('--base-url', default='http://localhost:11434/v1'); ap.add_argument('--ctx-chars', type=int, default=60000)
    ap.add_argument('--prompt-variant', default='a', choices=('a', 'b')); ap.add_argument('--seed', type=int, default=20261203)
    a = ap.parse_args()
    out = H / 'outputs'; out.mkdir(exist_ok=True); csv_p = out / f'codes_{a.coder}.csv'; raw_p = out / f'raw_{a.coder}.jsonl'
    done = {r['item_id'] for r in csv.DictReader(open(csv_p, encoding='utf-8'))} if csv_p.exists() else set()
    items = [r for r in csv.DictReader(open(H.parent / 'analysis/items.csv', encoding='utf-8')) if r['direction'] in ('SPEC', 'IMPL')]
    props = {}
    for s, p in PKG.items():
        for r in csv.DictReader(open(E / p / 'items.csv', encoding='utf-8')): props[(s, r['item_id'])] = r['proposition']
    fields = ['item_id', 'sample', 'divergence_kind', 'contract_specificity', 'confidence', 'rationale', 'parse_ok', 'model', 'variant']
    new = not csv_p.exists(); fc = open(csv_p, 'a', newline='', encoding='utf-8'); w = csv.DictWriter(fc, fieldnames=fields, lineterminator='\n')
    if new: w.writeheader()
    system = SYS_A if a.prompt_variant == 'a' else SYS_B
    for n, it in enumerate(items, 1):
        if it['item_id'] in done: continue
        d = E / PKG[it['sample']] / it['item_id']
        user = (f'{INSTR}\n\n## Item {it["item_id"]}\nProposition: {props[(it["sample"], it["item_id"])]}\n\n## Files\n'
                f'{files_text(d, a.ctx_chars)}\n\nReturn only JSON of the form {SCHEMA}')
        for attempt in range(3):
            try:
                t0 = time.time(); txt = call(a.base_url, a.model, system, user, a.seed); break
            except Exception as e:  # noqa: BLE001  (network/server hiccups)
                print(f'  {it["item_id"]}: attempt {attempt+1} failed: {type(e).__name__}', file=sys.stderr); time.sleep(10); txt = ''
        p = parse(txt)
        w.writerow({'item_id': it['item_id'], 'sample': it['sample'], **{k: p[k] for k in ('divergence_kind', 'contract_specificity', 'confidence', 'rationale', 'parse_ok')},
                    'model': a.model, 'variant': a.prompt_variant}); fc.flush()
        with open(raw_p, 'a', encoding='utf-8') as fr: fr.write(json.dumps({'item_id': it['item_id'], 'response': txt}) + '\n')
        print(f'[{n}/{len(items)}] {it["item_id"]} {p["divergence_kind"]} ({time.time()-t0:.0f}s)', flush=True)
    fc.close(); print('done', csv_p)


if __name__ == '__main__':
    main()
