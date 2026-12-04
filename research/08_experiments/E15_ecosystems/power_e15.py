"""E15 power note (E15_PLAN.md section 10): exact one-sided Fisher power and a repository-cluster simulation.
Offline, stdlib only: /usr/bin/python3 -I -B 08_experiments/E15_ecosystems/power_e15.py (about 1-2 minutes).
Base rates are from E14_RESULTS.md (J3=SAME items): P(SPEC|DEL)=.77, P(SPEC|ACC)=.12, ACC share .27, SAME .55, NONE .04."""
import math, random


def fisher(dS, dN, aS, aN):
    N, K, n = dN + aN, dS + aS, dN
    return sum(math.comb(K, x) * math.comb(N - K, n - x) for x in range(dS, min(K, n) + 1)) / math.comb(N, n)


def binom(n, k, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def power(dN, aN, pd, pa, alpha=.05):
    pw = 0
    for dS in range(dN + 1):
        bd = binom(dN, dS, pd)
        if bd < 1e-12:
            continue
        for aS in range(aN + 1):
            ba = binom(aN, aS, pa)
            if ba < 1e-12:
                continue
            if fisher(dS, dN, aS, aN) < alpha:
                pw += bd * ba
    return pw


def sim(nrep=300, n=53, repos=24, pd=.77, pa=.12, sd=.8, seed=7):
    """Full PASS rule (Fisher p<.05, cluster-bootstrap RD lower bound > 0, arms >= 8) under a repository random effect."""
    rng = random.Random(seed); ok = 0; ins = 0
    for _ in range(nrep):
        sizes = [1] * repos
        for _ in range(n - repos):
            sizes[rng.randrange(repos)] += 1
        items = []
        for r, sz in enumerate(sizes):
            u = rng.gauss(0, sd); acc = min(.9, max(.02, .27 + rng.gauss(0, .15)))
            for _ in range(sz):
                k = 'A' if rng.random() < acc else 'D'
                p = pd if k == 'D' else pa
                lg = math.log(p / (1 - p)) + u; pp = 1 / (1 + math.exp(-lg))
                items.append((r, k, 'S' if rng.random() < pp else 'I'))
        d = [x for x in items if x[1] == 'D']; a = [x for x in items if x[1] == 'A']
        if min(len(d), len(a)) < 8:
            ins += 1; continue
        p = fisher(sum(x[2] == 'S' for x in d), len(d), sum(x[2] == 'S' for x in a), len(a))
        byr = {}
        for x in items:
            byr.setdefault(x[0], []).append(x)
        keys = sorted(byr); rds = []; rr = random.Random(1)
        for _ in range(500):
            s = [x for k in (rr.choice(keys) for _ in keys) for x in byr[k]]
            dd = [x for x in s if x[1] == 'D']; aa = [x for x in s if x[1] == 'A']
            if dd and aa:
                rds.append(sum(x[2] == 'S' for x in dd) / len(dd) - sum(x[2] == 'S' for x in aa) / len(aa))
        rds.sort(); lo = rds[int(.025 * len(rds))]
        if p < .05 and lo > 0:
            ok += 1
    return ok / nrep, ins / nrep


def main():
    for n_si in (120, 100, 80):  # E15 target: 60 SPEC+IMPL items per ecosystem = 120 in total
        for same in (.55, .40):
            for accshare in (.27, .15):
                n = round(n_si * .96 * same); aN = round(n * accshare); dN = n - aN
                if aN < 8:
                    print(n_si, same, accshare, 'n', n, 'arms', dN, aN, 'INSUFFICIENT'); continue
                pa = .12; md = None
                for k in range(1, 89):
                    if power(dN, aN, pa + k / 100, pa) >= .8:
                        md = k / 100; break
                print(n_si, same, accshare, 'n', n, 'arms', dN, aN, 'pow(.77/.12)=%.3f' % power(dN, aN, .77, .12),
                      'MDE_RD(pa=.12)=', md, 'pow(.60/.25)=%.3f' % power(dN, aN, .60, .25))
    for n in (63, 46, 53):
        for s in (.27, .20, .15):
            print(f'P(ACC arm < 8) n={n} share {s}:', round(sum(binom(n, k, s) for k in range(8)), 4))
    for pd, pa in ((.77, .12), (.65, .25), (.60, .30)):
        print('cluster sim n=63 repos=28', pd, pa, '(PASS, INSUFFICIENT) =', sim(n=63, repos=28, pd=pd, pa=pa))
    print('cluster sim n=46 repos=22 .77/.12 (PASS, INSUFFICIENT) =', sim(n=46, repos=22))


if __name__ == '__main__':
    main()
