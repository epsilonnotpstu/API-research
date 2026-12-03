"""Self-test of score_hv.py with synthetic data. Run: /usr/bin/python3 -I -B test_score_hv.py"""
import contextlib, csv, io, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_hv as S  # noqa: E402


def w(p, header, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'w', newline='') as f:
        x = csv.writer(f); x.writerow(header); x.writerows(rows)


def main():
    ok = 0
    assert abs(S.fisher_one_sided(26, 33, 0, 11) - 4.2e-6) < 5e-6; ok += 1        # E7-like table, p < 1e-4
    assert S.kappa(list('AABB'), list('AABB')) == 1.0; ok += 1
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / 'hv'; n = 40; ids = [f'H{i:03d}' for i in range(1, n + 1)]
        w(root / 'key/hv_key.csv', ['hv_id', 'sample', 'item_id', 'repo', 'cluster'], [[h, 'Q_E13', f'Q{i:02d}', f'r{i%8}', f'c{i}'] for i, h in enumerate(ids)])
        kinds = ['DELIBERATE' if i < 25 else 'ACCIDENTAL' for i in range(n)]
        dirs = ['SPEC' if (i < 20 or i == 39) else 'IMPL' for i in range(n)]
        w(root.parent / 'analysis/items.csv', ['sample', 'item_id', 'direction', 'gpt_kind', 'claude_kind'],
          [['Q_E13', f'Q{i:02d}', dirs[i], kinds[i], kinds[i]] for i in range(n)])
        A = [[h, kinds[i], 'GENERIC', '3', ''] for i, h in enumerate(ids)]; B = [list(r) for r in A]; B[0][1] = 'ACCIDENTAL'
        w(root / 'kit/annotator_A.csv', ['item_id', 'divergence_kind', 'contract_specificity', 'confidence', 'note'], A)
        w(root / 'kit/annotator_B.csv', ['item_id', 'divergence_kind', 'contract_specificity', 'confidence', 'note'], B)
        w(root / 'kit/adjudication.csv', ['item_id', 'divergence_kind', 'reason'], [['H001', 'DELIBERATE', 'x']])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): S.score(root)
        o = buf.getvalue()
        assert 'raw agreement 39/40' in o and '-> PASS' in o, o; ok += 1
        assert 'DELIBERATE->SPEC 20/25 vs ACCIDENTAL->SPEC 1/15' in o, o; ok += 1
        assert 'agree 40, kappa 1.000 -> PASS' in o, o; ok += 1
        w(root / 'kit/adjudication.csv', ['item_id', 'divergence_kind', 'reason'], [])
        try:
            with contextlib.redirect_stdout(io.StringIO()): S.score(root)
            raise AssertionError('missing adjudication accepted')
        except ValueError: ok += 1
    print(f'test_score_hv: {ok}/6 PASS')


if __name__ == '__main__':
    main()
