"""Contamination scorer (CONTAM_PLAN.md). Mechanical; run once after outputs/contam_*.csv and contam_meta.csv are frozen:
  /usr/bin/python3 -I -B score_contam.py --coders O1 O2 [--kinds O1 O2] [--meta contam_meta.csv] [--release MODEL=YYYY-MM-DD ...]
       > contam_score_output.txt
Inputs: ../analysis/items.csv (truth: direction, fix_commit), outputs/contam_<C>.csv (run_contam.py), optional contam_meta.csv
(fix_commit, owner_repo, commit_date, subject, changed_files; built by the supervisor with git, see CONTAM_PLAN.md), optional
outputs/codes_<K>.csv (the OM kind pair). Without meta, the meta-dependent analyses print NOT EVALUATED.
Tests: H-C1 (bare direction guess vs majority rate), H-C2 (named vs anonymised, McNemar), H-C3 (commit-subject recall,
difference-in-differences), H-C4 (kind x direction on post-release fixes) + sensitivities and descriptives."""
import argparse, collections, csv, math, random, re
from pathlib import Path

H = Path(__file__).resolve().parent; KINDS = ('DELIBERATE', 'ACCIDENTAL'); NEAR = 0.8
# Upper bounds on training-data cutoff = public release date of the weights (CONTAM_PLAN.md, table "Release dates").
RELEASE = (('qwen2.5', '2024-09-19'), ('llama3.3', '2024-12-06'), ('llama3.1', '2024-07-23'), ('gemma2', '2024-06-27'))
STOP = set('a an and are as at be by for from in into is it of on or the to with this that fix fixes fixed'.split())


def tokens(s):
    return [t for t in re.findall(r'[a-z0-9]+', (s or '').lower()) if t not in STOP]


def f1(pred, ref):
    p, r = tokens(pred), tokens(ref)
    if not p or not r: return 0.0
    common = sum((collections.Counter(p) & collections.Counter(r)).values())
    if not common: return 0.0
    pr, rc = common / len(p), common / len(r)
    return 2 * pr * rc / (pr + rc)


def binom_sf(k, n, p):
    """P(X >= k), X ~ Bin(n, p)."""
    return min(1.0, sum(math.comb(n, x) * p ** x * (1 - p) ** (n - x) for x in range(k, n + 1)))


def fisher_one_sided(dS, dN, aS, aN):
    """P(table at least as extreme) for H1: P(S | D) > P(S | A). Same as score_om.py."""
    N, K, n = dN + aN, dS + aS, dN
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(dS, min(K, n) + 1)) / math.comb(N, n)


def signflip_p(diffs, B=10000, seed=20261204):
    """One-sided (mean > 0) random sign-flip permutation test."""
    if not diffs: return float('nan')
    rng = random.Random(seed); obs = sum(diffs) / len(diffs)
    ge = sum(sum(d if rng.random() < .5 else -d for d in diffs) / len(diffs) >= obs - 1e-12 for _ in range(B))
    return (1 + ge) / (B + 1)


def within_cluster_perm_p(guess, truth, cluster, B=10000, seed=20261204):
    """One-sided p for #correct, permuting truth labels within clusters (keeps each cluster's base rate)."""
    rng = random.Random(seed); ids = sorted(guess); obs = sum(guess[i] == truth[i] for i in ids)
    by = collections.defaultdict(list)
    for i in ids: by[cluster[i]].append(i)
    ge = 0
    for _ in range(B):
        c = 0
        for members in by.values():
            lab = [truth[i] for i in members]; rng.shuffle(lab)
            c += sum(guess[i] == l for i, l in zip(members, lab))
        ge += c >= obs
    return (1 + ge) / (B + 1)


def kind_test(ids, kind, T, cluster, B=2000):
    """Kind x direction on the given items: (text, verdict). Fisher one-sided + cluster bootstrap RD CI (as score_om.py)."""
    dS = sum(kind[i] == 'DELIBERATE' and T[i] == 'SPEC' for i in ids); dN = sum(kind[i] == 'DELIBERATE' for i in ids)
    aS = sum(kind[i] == 'ACCIDENTAL' and T[i] == 'SPEC' for i in ids); aN = sum(kind[i] == 'ACCIDENTAL' for i in ids)
    if min(dN, aN) < 10: return f'{dS}/{dN} vs {aS}/{aN} (n={len(ids)})', 'INSUFFICIENT'
    p = fisher_one_sided(dS, dN, aS, aN); rng = random.Random(1); by = collections.defaultdict(list)
    for i in ids: by[cluster[i]].append(i)
    keys = sorted(by); rds = []
    for _ in range(B):
        s = [x for k in (rng.choice(keys) for _ in keys) for x in by[k]]
        d = [i for i in s if kind[i] == 'DELIBERATE']; c = [i for i in s if kind[i] == 'ACCIDENTAL']
        if d and c: rds.append(sum(T[i] == 'SPEC' for i in d) / len(d) - sum(T[i] == 'SPEC' for i in c) / len(c))
    rds.sort(); lo, hi = (rds[int(.025 * len(rds))], rds[int(.975 * len(rds)) - 1]) if rds else (float('nan'),) * 2
    v = 'PASS' if p < .05 and lo > 0 else 'FAIL'
    return f'{dS}/{dN} vs {aS}/{aN} (n={len(ids)}); p={p:.3g}; RD {dS/dN-aS/aN:.3f} [{lo:.3f}, {hi:.3f}]', v


def release_of(model, overrides):
    m = model.lower()
    for k, v in overrides.items():
        if k.lower() in m: return v
    for k, v in RELEASE:
        if k in m: return v
    return None


def read_csv(p):
    with open(p, encoding='utf-8') as f: return list(csv.DictReader(f))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--coders', nargs='+', required=True); ap.add_argument('--kinds', nargs=2)
    ap.add_argument('--meta', default=str(H / 'contam_meta.csv')); ap.add_argument('--release', nargs='*', default=[])
    ap.add_argument('--items', default=str(H.parent / 'analysis/items.csv')); ap.add_argument('--out-dir', default=str(H / 'outputs'))
    a = ap.parse_args(argv); out = Path(a.out_dir)
    items = {r['item_id']: r for r in read_csv(a.items) if r['direction'] in ('SPEC', 'IMPL')}
    ids = sorted(items); T = {i: items[i]['direction'] for i in ids}
    repo = {i: items[i]['repo'] for i in ids}; clus = {i: (items[i]['sample'], items[i]['repo']) for i in ids}
    overrides = dict(x.split('=', 1) for x in a.release)
    meta = {r['fix_commit']: r for r in read_csv(a.meta)} if Path(a.meta).exists() else None
    if meta is None: print(f'NOTE: {a.meta} missing -> H-C3, fam, S-post, S-unfamiliar NOT EVALUATED')
    nS = sum(T[i] == 'SPEC' for i in ids); p0 = max(nS, len(ids) - nS) / len(ids)
    print(f'items {len(ids)}; SPEC {nS}; majority-class rate {p0:.3f}')

    R = {}; models = set(); signals = []
    for c in a.coders:
        rows = read_csv(out / f'contam_{c}.csv'); d = collections.defaultdict(dict)
        for r in rows: d[r['probe']][r['item_id']] = r
        for pr in ('dir_bare', 'dir_anon', 'dir_named', 'commit_named', 'commit_anon'):
            miss = [i for i in ids if i not in d[pr]]
            if miss: raise SystemExit(f'coder {c} probe {pr} incomplete: {len(miss)} items missing')
        R[c] = d; models |= {r['model'] for r in rows}
        pf = collections.Counter(r['probe'] for r in rows if r['parse_ok'] != 'True')
        print(f'\n== coder {c} ({", ".join(sorted({r["model"] for r in rows}))}); parse failures {dict(pf) or 0}')
        ok = {pr: {i: d[pr][i]['answer'] == T[i] for i in ids} for pr in ('dir_bare', 'dir_anon', 'dir_named')}
        # H-C1
        k = sum(ok['dir_bare'].values()); p1 = binom_sf(k, len(ids), p0)
        pp = within_cluster_perm_p({i: d['dir_bare'][i]['answer'] for i in ids}, T, repo)
        guessS = sum(d['dir_bare'][i]['answer'] == 'SPEC' for i in ids)
        print(f'   H-C1 dir_bare accuracy {k}/{len(ids)} = {k/len(ids):.3f} vs {p0:.3f}; binomial p={p1:.3g} -> '
              f'{"SIGNAL" if p1 < .05 else "no signal"}; within-repo permutation p={pp:.3g}; answered SPEC {guessS}; '
              f'remembered=yes {sum(d["dir_bare"][i]["remembered"] == "yes" for i in ids)}')
        if p1 < .05: signals.append(f'H-C1 {c}')
        # H-C2
        b = sum(ok['dir_named'][i] and not ok['dir_anon'][i] for i in ids); cc = sum(ok['dir_anon'][i] and not ok['dir_named'][i] for i in ids)
        p2 = binom_sf(b, b + cc, .5) if b + cc else 1.0
        print(f'   H-C2 dir_named {sum(ok["dir_named"].values())}/{len(ids)} vs dir_anon {sum(ok["dir_anon"].values())}/{len(ids)}; '
              f'discordant {b}:{cc}; exact McNemar one-sided p={p2:.3g} -> {"SIGNAL" if p2 < .05 else "no signal"}')
        if p2 < .05: signals.append(f'H-C2 {c}')
        # H-C3
        if meta is not None:
            subj = {i: meta[items[i]['fix_commit']]['subject'] for i in ids if items[i]['fix_commit'] in meta}
            files = {i: meta[items[i]['fix_commit']]['changed_files'].replace('|', ' ') for i in subj}
            def did(field, ref):
                diffs = []
                for i in sorted(ref):
                    oth = sorted({items[j]['fix_commit'] for j in ref if repo[j] == repo[i] and items[j]['fix_commit'] != items[i]['fix_commit']})
                    if not oth: continue
                    rf = {items[j]['fix_commit']: ref[j] for j in ref}
                    e = {}
                    for cond in ('commit_named', 'commit_anon'):
                        pred = d[cond][i][field].replace('|', ' ')
                        e[cond] = f1(pred, ref[i]) - sum(f1(pred, rf[o]) for o in oth) / len(oth)
                    diffs.append(e['commit_named'] - e['commit_anon'])
                return diffs
            ds = did('subject', subj); p3 = signflip_p(ds)
            near = [i for i in subj if f1(d['commit_named'][i]['subject'], subj[i]) >= NEAR]
            exact = [i for i in subj if tokens(d['commit_named'][i]['subject']) == tokens(subj[i]) and tokens(subj[i])]
            thr = .05 * len(subj); sig3 = (ds and p3 < .05) or len(near) >= thr
            print(f'   H-C3 subject DiD (named - anon excess over same-repo fixes): n={len(ds)}, mean {sum(ds)/len(ds) if ds else float("nan"):.4f}, '
                  f'sign-flip p={p3:.3g}; named near-exact (F1>={NEAR}) {len(near)}/{len(subj)}, exact {len(exact)} (threshold {thr:.1f}) -> '
                  f'{"SIGNAL" if sig3 else "no signal"}')
            if sig3: signals.append(f'H-C3 {c}')
            dp = did('paths', files)
            print(f'   (secondary) changed-path DiD: n={len(dp)}, mean {sum(dp)/len(dp) if dp else float("nan"):.4f}, p={signflip_p(dp):.3g}')
            per = collections.defaultdict(lambda: [0, 0, 0])
            for i in subj: per[repo[i]][0] += 1
            for i in near: per[repo[i]][1] += 1
            for i in exact: per[repo[i]][2] += 1
            print('   per repo (items/near-exact/exact): ' + '; '.join(f'{r} {v[0]}/{v[1]}/{v[2]}' for r, v in sorted(per.items())))
            R[c]['_near'] = set(near)
            own = {}
            for i in ids:
                if items[i]['fix_commit'] in meta: own[repo[i]] = meta[items[i]['fix_commit']]['owner_repo'].strip().lower()
            fam = {r['repo']: r['answer'].strip().lower() == own.get(r['repo'], '\0') for r in d['fam'].values()}
            R[c]['_fam'] = fam
            print(f'   (descriptive) fam: owner/name identified for {sum(fam.values())}/{len(fam)} repositories')
        print(f'   (descriptive) proposition-only direction accuracy (dir_anon) {sum(ok["dir_anon"].values())/len(ids):.3f}')
        R[c]['_ok'] = ok

    print(f'\nCONTAMINATION SIGNAL (any of H-C1..H-C3, any coder, uncorrected by design): {"YES: " + ", ".join(signals) if signals else "none"}')

    # H-C4
    if a.kinds:
        A, B = ({r['item_id']: r for r in read_csv(out / f'codes_{k}.csv')} for k in a.kinds)
        kd = lambda X, i: X[i]['divergence_kind'].strip().upper() if i in X else ''
        kind = {i: kd(A, i) if kd(A, i) == kd(B, i) and kd(A, i) in KINDS else 'UNCLEAR' for i in ids}
        models |= {r['model'] for X in (A, B) for r in X.values()}; ksrc = f'OM final kinds {a.kinds[0]}/{a.kinds[1]}'
    else:
        kind = {i: items[i]['gpt_kind'] for i in ids}; ksrc = 'gpt_kind (no --kinds given)'
    gpt = {i: items[i]['gpt_kind'] for i in ids}
    subsets = collections.OrderedDict()
    rel = {m: release_of(m, overrides) for m in sorted(models)}
    if meta is not None and all(rel.values()):
        cut = max(rel.values())
        date = {i: meta[items[i]['fix_commit']]['commit_date'][:10] for i in ids if items[i]['fix_commit'] in meta}
        subsets['S-post (primary)'] = [i for i in ids if date.get(i, '') > cut]
        print(f'\nrelease dates {rel}; S-post = fix committed after {cut}; dated items {len(date)}/{len(ids)}')
        for c in a.coders:
            okb = R[c]['_ok']['dir_bare']; pre = [i for i in date if date[i] <= cut]; post = [i for i in date if date[i] > cut]
            cs, cn = sum(okb[i] for i in pre), len(pre); ps, pn = sum(okb[i] for i in post), len(post)
            pv = fisher_one_sided(cs, cn, ps, pn) if cn and pn else float('nan')
            print(f'   (descriptive) {c} dir_bare accuracy pre {cs}/{cn} vs post {ps}/{pn}; one-sided Fisher p={pv:.3g}')
    else:
        print(f'\nS-post NOT EVALUATED (meta missing or unknown release date: {rel}); pass --release MODEL=YYYY-MM-DD')
    subsets['S-unguessed'] = [i for i in ids if not any(R[c]['_ok']['dir_bare'][i] for c in a.coders)]
    subsets['S-norecall'] = [i for i in ids if not any(R[c][p][i]['remembered'] == 'yes' for c in a.coders
                                                      for p in ('dir_bare', 'dir_named', 'commit_named'))
                             and not any(i in R[c].get('_near', ()) for c in a.coders)]
    if meta is not None:
        subsets['S-unfamiliar'] = [i for i in ids if not any(R[c]['_fam'].get(repo[i], False) for c in a.coders)]
    subsets['all items (reference)'] = ids
    print(f'\nH-C4 kind x direction on contamination-free subsets; kinds: {ksrc}')
    for name, s in subsets.items():
        txt, v = kind_test(s, kind, T, clus)
        tag = f'-> {v}' if name.startswith('S-post') else f'({v}, sensitivity)'
        print(f'   {name}: {txt} {tag}')
        if a.kinds:
            txt2, v2 = kind_test(s, gpt, T, clus); print(f'      gpt_kind: {txt2} ({v2})')


if __name__ == '__main__':
    main()
