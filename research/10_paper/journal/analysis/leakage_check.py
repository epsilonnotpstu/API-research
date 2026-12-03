"""Post-hoc leakage check (Reviewer 2, M-leakage): do miner propositions carry causal/omission vocabulary that encodes the kind?
Counts propositions with omission/causal cues by GPT kind, and recomputes the kind x direction association among items WITHOUT
any cue (descriptive; not pre-registered). Run: /usr/bin/python3 -I -B leakage_check.py"""
import csv, math, re, collections
from pathlib import Path
D = [r for r in csv.DictReader(open(Path(__file__).with_name('items.csv'), encoding='utf-8')) if r['direction'] in ('SPEC', 'IMPL')]
CUE = re.compile(r"\b(omit\w*|never|missing|lacks?|lacking|ignor\w*|forg[eo]t\w*|fails? to|does not (?:handle|set|check|map|read|validate|return|include|declare|apply|use)|"
                 r"doesn't|unhandled|not set|no (?:mapping|handler|check|validation|branch)|without|null|exception|crash\w*|accidental\w*|by mistake|bug)\b", re.I)
def lo(t):
    dS, dN, aS, aN = t; a, b, c, d = dS + .5, dN - dS + .5, aS + .5, aN - aS + .5
    y = math.log(a * d / (b * c)); s = math.sqrt(1/a + 1/b + 1/c + 1/d); return math.exp(y), math.exp(y - 1.96*s), math.exp(y + 1.96*s)
for k in ('gpt_kind', 'claude_kind'):
    kd = [r for r in D if r[k] in ('DELIBERATE', 'ACCIDENTAL')]
    ct = collections.Counter((r[k], bool(CUE.search(r['proposition']))) for r in kd)
    print(f'== {k}: cue present by kind: DELIBERATE {ct[("DELIBERATE", True)]}/{ct[("DELIBERATE", True)]+ct[("DELIBERATE", False)]}, '
          f'ACCIDENTAL {ct[("ACCIDENTAL", True)]}/{ct[("ACCIDENTAL", True)]+ct[("ACCIDENTAL", False)]}')
    for lab, sub in (('no cue', [r for r in kd if not CUE.search(r['proposition'])]), ('cue', [r for r in kd if CUE.search(r['proposition'])])):
        t = (sum(r[k] == 'DELIBERATE' and r['direction'] == 'SPEC' for r in sub), sum(r[k] == 'DELIBERATE' for r in sub),
             sum(r[k] == 'ACCIDENTAL' and r['direction'] == 'SPEC' for r in sub), sum(r[k] == 'ACCIDENTAL' for r in sub))
        o = lo(t); print(f'   items with {lab}: {t[0]}/{t[1]} vs {t[2]}/{t[3]}; OR {o[0]:.1f} [{o[1]:.1f}, {o[2]:.1f}]')
print('direction by cue (all items):', dict(collections.Counter((r['direction'], bool(CUE.search(r['proposition']))) for r in D)))
