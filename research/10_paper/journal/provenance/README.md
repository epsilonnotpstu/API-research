# Provenance of freeze timings

**The one-time history rewrite.** On 2026-11-23 the history was rewritten once, to remove assistant co-author trailers from commit messages.
- `main` and `r1-pilot-2026-11-14` were rewritten, 109 commits in all. The old-to-new hash map is in `COMMIT_HASH_MAP.txt` at the repository root.
- File contents were not changed. All 109 old/new pairs have **identical git tree hashes**, which was checked against the pre-rewrite backup bundle `git_backup_before_coauthor_rewrite_20261123.bundle`.
- That bundle is kept outside the repository and will be deposited with the archive.
- The history will not be rewritten again.

**Third-party timestamps.** `github_activity_20261205.json` is the GitHub repository activity log, saved on 2026-12-05 (`gh api repos/<owner>/<repo>/activity`). It records every push since 2026-10-19 with its server-side time and before/after SHAs.
- `push_times.py` maps each commit to the time GitHub first received it. This covers the pre-rewrite originals, which are fetched from the bundle.
- The result is in `push_times.tsv`.
- Every commit on the current `main`, and all 109 pre-rewrite originals, have a GitHub receipt time.

**Late pushes.** Measured on the original hashes, most freeze commits reached GitHub within an hour of their committer date. Commits pushed more than an hour later include:

| Commit | Content | Lag |
|---|---|---|
| `c48961e` | T50b continuation | 12.2 h |
| `2e33cbd` | E15 freeze F2 | 12.0 h |
| — | OM deviations D2–D4 | 3–11 h |
| `4440095` | R3 scoring | 3.8 h |

For these commits, the GitHub time does not by itself show that the freeze came before the data it governs. This is disclosed.

**From 2026-12-05.** Every freeze commit is pushed immediately. A snapshot of the repository (Software Heritage and/or Zenodo) is taken at submission.

## Line endings of frozen CSV files (fixed 2026-12-05, commit be9ef95)
- Python's `csv` module writes CRLF line endings, and the repository had `core.autocrlf=input`. So 156 frozen CSV files (blind codes and propositions from R3, R4, E8–E15 and others) were committed with LF endings, while their freeze manifests hash the original CRLF bytes, which are kept in the working tree.
- A fresh clone of commits before be9ef95 therefore fails `sha256sum -c` for those files. The content is the same once line endings are normalised.
- Commit be9ef95 adds `.gitattributes` (`*.csv -text`) and stores the original bytes again. From then on, every tracked file listed in a freeze manifest verifies byte for byte, 582 files in all.
- Ten files are the exception. Each changed after its freeze for a documented reason:
  - E15 ED5/ED7: `review_e15.py`, `build_e15.py` (addendum hashes);
  - E12 D1: `score_e12.py`;
  - HV amendment 1: `ANNOTATOR_GUIDE.md` (re-frozen in `hv_amendment1_freeze.sha256`);
  - append-only deviation and amendment logs, and the README;
  - the paused `kind_spotcheck.csv`.
