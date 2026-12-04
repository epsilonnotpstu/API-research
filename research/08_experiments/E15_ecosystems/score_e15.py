#!/usr/bin/python3
"""E15 scorer (E15_PLAN.md section 8). Frozen with the plan (F0), before mining. Run from research/:
    /usr/bin/python3 -I -B 08_experiments/E15_ecosystems/score_e15.py [--root R] [--out F]
Decision rule, Fisher test, cluster bootstrap and kappa are E14's frozen functions (E14_blindall/score_e14.py),
loaded unchanged. Inputs: E15_ecosystems/key/e15_key.csv; E2_labelling/e15_write_b*/props_W4.csv;
e15_match/match_J5.csv, match_J6.csv; e15_code_b*/codes_K9.csv, codes_K10.csv; optional (descriptive only)
e15_recode_b*/codes_K11.csv, codes_K12.csv."""
import argparse
import collections
import csv
from pathlib import Path
import runpy
import sys

S14 = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'E14_blindall/score_e14.py'))
KINDS, DEC, CUE = S14['KINDS'], S14['DEC'], S14['CUE']
rd, merged, kind, fin, kappa, analyse, fisher = S14['rd'], S14['merged'], S14['kind'], S14['fin'], S14['kappa'], S14['analyse'], S14['fisher_one_sided']
csv.field_size_limit(sys.maxsize)
ROLES = dict(writer='W4', matchers=('J5', 'J6'), coders=('K9', 'K10'), recoders=('K11', 'K12'))


def load(root):
    root = Path(root); E = root / 'E2_labelling'
    key = rd(root / 'E15_ecosystems/key/e15_key.csv')
    W = merged(E, 'e15_write_b*', f'props_{ROLES["writer"]}.csv')
    Ja, Jb = (rd(E / f'e15_match/match_{j}.csv') for j in ROLES['matchers'])
    Ka, Kb = (merged(E, 'e15_code_b*', f'codes_{k}.csv') for k in ROLES['coders'])
    Ra, Rb = (merged(E, 'e15_recode_b*', f'codes_{k}.csv') for k in ROLES['recoders'])
    return key, W, Ja, Jb, Ka, Kb, Ra, Rb


def score(root, out=None):
    key, W, Ja, Jb, Ka, Kb, Ra, Rb = load(root)
    allids = sorted(key)
    miss = [i for i in allids if i not in W]
    if miss:
        raise ValueError(f'writer missing {len(miss)} items, e.g. {miss[:3]}')
    T = {i: key[i]['truth_direction'].strip().upper() for i in allids}
    repo = {i: key[i]['ecosystem'] + ':' + key[i]['repo'] for i in allids}
    eco = {i: key[i]['ecosystem'] for i in allids}; mode = {i: key[i]['contract_mode'] for i in allids}
    none = {i for i in allids if W[i]['proposition'].strip().upper() in ('NONE', '')}
    m1 = {i: (Ja.get(i, {}).get('match') or 'NONE').strip().upper() for i in allids}
    m2 = {i: (Jb.get(i, {}).get('match') or 'NONE').strip().upper() for i in allids}
    kd = {i: fin(Ka, Kb, i) for i in allids}
    coded = [i for i in allids if i not in none]
    cue = {i for i in coded if CUE.search(W[i]['proposition'])}
    res = []
    print(f'== E15: items {len(allids)}; truth {dict(collections.Counter(T.values()))}; ecosystems {dict(collections.Counter(eco.values()))}; '
          f'modes {dict(collections.Counter(mode.values()))}; writer NONE {len(none)}')
    print(f'   match {ROLES["matchers"][0]}: {dict(collections.Counter(m1.values()))}; {ROLES["matchers"][1]}: {dict(collections.Counter(m2.values()))}; '
          f'kappa {kappa([m1[i] for i in allids], [m2[i] for i in allids]):.3f}')
    print(f'   coder kappa {kappa([kind(Ka, i) or "MISSING" for i in coded], [kind(Kb, i) or "MISSING" for i in coded]):.3f}; '
          f'final kinds {dict(collections.Counter(kd[i] for i in coded))}')
    share = len(cue) / len(coded) if coded else float('nan')
    print(f'   H-E15-2 banned-cue propositions: {len(cue)}/{len(coded)} = {share:.3f} -> {"PASS" if share <= .10 else "FAIL (cue-free sensitivity below)"}')
    res.append(('H-E15-2', f'{len(cue)}/{len(coded)}'))
    base = [i for i in allids if T[i] in DEC and i not in none]
    same = [i for i in base if m1[i] == 'SAME']
    analyse('H-E15-1 (J5=SAME)', same, kd, T, repo, res, True)
    analyse('sens (a) J5 in SAME/PARTIAL', [i for i in base if m1[i] in ('SAME', 'PARTIAL')], kd, T, repo, res)
    analyse('sens (b) J5=J6=SAME', [i for i in base if m1[i] == 'SAME' and m2[i] == 'SAME'], kd, T, repo, res)
    analyse('sens (c) cue-free props', [i for i in same if i not in cue], kd, T, repo, res)
    print('   -- secondary (same rule; not confirmatory)')
    for e in sorted(set(eco.values())):
        analyse(f'   ecosystem {e}', [i for i in same if eco[i] == e], kd, T, repo, res)
    for m in sorted(set(mode.values())):
        analyse(f'   contract mode {m}', [i for i in same if mode[i] == m], kd, T, repo, res)
    print('   -- descriptive')
    for d in ('SPEC', 'IMPL', 'BOTH'):
        ids = [i for i in allids if T[i] == d and i not in none]
        print(f'   truth {d}: J5=SAME {sum(m1[i] == "SAME" for i in ids)}/{len(ids)}; kinds {dict(collections.Counter(kd[i] for i in ids))}')
    both = [i for i in allids if T[i] == 'BOTH' and i not in none and m1[i] == 'SAME']
    print(f'   BOTH items (J5=SAME): kinds {dict(collections.Counter(kd[i] for i in both))}')
    res.append(('BOTH kinds', str(dict(collections.Counter(kd[i] for i in both)))))
    analyse('   negative control J5=DIFFERENT', [i for i in base if m1[i] == 'DIFFERENT'], kd, T, repo, res)
    worst = None
    for r in sorted(set(repo[i] for i in same)):
        ids = [i for i in same if repo[i] != r]
        d = [i for i in ids if kd[i] == 'DELIBERATE']; a = [i for i in ids if kd[i] == 'ACCIDENTAL']
        if d and a:
            p = fisher(sum(T[i] == 'SPEC' for i in d), len(d), sum(T[i] == 'SPEC' for i in a), len(a))
            worst = max(worst or (p, r), (p, r))
    print(f'   leave-one-repository-out: largest p {worst[0]:.3g} without {worst[1]}' if worst else '   leave-one-repository-out: n/a')
    if Ra or Rb:
        # Optional second-family re-coding: descriptive only, never a verdict.
        rk = {i: fin(Ra, Rb, i) for i in allids}
        both_coded = [i for i in coded if i in Ra and i in Rb]
        agree = [i for i in both_coded if kd[i] in KINDS and rk[i] in KINDS]
        print(f'   second-family re-coding ({"/".join(ROLES["recoders"])}): {len(both_coded)} items; recoder kappa '
              f'{kappa([kind(Ra, i) or "MISSING" for i in both_coded], [kind(Rb, i) or "MISSING" for i in both_coded]):.3f}; '
              f'final vs K9/K10 final {sum(kd[i] == rk[i] for i in agree)}/{len(agree)}, kappa {kappa([kd[i] for i in agree], [rk[i] for i in agree]):.3f}')
        analyse('   descriptive: H-E15-1 population with re-coded kinds', [i for i in same if i in both_coded], rk, T, repo, res)
    else:
        print('   second-family re-coding: not run')
    if out:
        with open(out, 'w', newline='') as fh:
            w = csv.writer(fh, lineterminator='\n'); w.writerow(['measure', 'result']); w.writerows(res)
    return res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root', default=str(Path(__file__).resolve().parents[1])); ap.add_argument('--out')
    a = ap.parse_args(); score(a.root, a.out)


if __name__ == '__main__':
    main()
