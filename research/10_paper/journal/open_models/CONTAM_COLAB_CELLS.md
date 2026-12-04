# Colab cells: contamination check (CONTAM_PLAN.md)

Paste these cells into `R1_open_models_colab.ipynb` **after** the existing setup cells:
- cell 2: Drive mount + unzip, which defines `$DRIVE` and `$OM`;
- cell 4: tier/models, which defines `O1` and `O2`;
- cell 5: Ollama + `-long` variants.

The kind run (cells 7–8) should be complete. The contamination run uses the same models.

**Before you start:**
- Upload the frozen contamination files to `MyDrive/R1_open/contam/`. The existing bundle does not contain them:
  - `run_contam.py`
  - `score_contam.py`
  - `CONTAM_PLAN.md`
  - `contam_plan_freeze.sha256`
- No item files are needed. The probes read only `analysis/items.csv` and the package `items.csv` files, which are already in the bundle.

### Cell C1: install the frozen contamination files and check the freeze
```python
!cp "$DRIVE"/contam/run_contam.py "$DRIVE"/contam/score_contam.py "$DRIVE"/contam/CONTAM_PLAN.md "$DRIVE"/contam/contam_plan_freeze.sha256 "$OM"/
!cd "$OM" && sha256sum -c contam_plan_freeze.sha256
L1, L2 = O1.replace(':', '-') + '-long', O2.replace(':', '-') + '-long'   # same as the kind run (cell 7)
print(L1, L2)
```

### Cell C2: probes for O1 (resumable; about 1,145 short requests)
```python
!cd "$OM" && python3 -I -B run_contam.py --model "$L1" --coder O1
```

### Cell C3: probes for O2
```python
!cd "$OM" && python3 -I -B run_contam.py --model "$L2" --coder O2
```
If Colab disconnects:
1. re-run cells 2, 4, 5 and C1;
2. re-run C2 or C3.

Rows already in `outputs/contam_O*.csv` are skipped. Outputs live on Drive through the `outputs` symlink.

### Cell C4: freeze the outputs (once, after both runs finish)
```python
!cd "$OM" && sha256sum outputs/contam_O1.csv outputs/contam_O2.csv > "$DRIVE/contam_outputs_freeze.sha256" && cat "$DRIVE/contam_outputs_freeze.sha256"
!cd "$OM" && grep -c . outputs/contam_O1.csv outputs/contam_O2.csv   # expect 1146 lines each (header + 1145)
```

### Cell C5 (optional): preliminary score without commit metadata
This prints H-C1, H-C2, S-unguessed and S-norecall. H-C3, `fam`, S-post and S-unfamiliar need `contam_meta.csv`, which the supervisor builds offline (CONTAM_PLAN.md, "Metadata"). The binding score is run once, offline, after that file is frozen.
```python
!cd "$OM" && python3 -I -B score_contam.py --coders O1 O2 --kinds O1 O2 --meta /nonexistent | tee "$DRIVE/contam_score_prelim.txt"
```

Finally, download from `MyDrive/R1_open/` and give them to Claude/the supervisor:
- `outputs/contam_O1.csv`, `outputs/contam_O2.csv`;
- `outputs/contam_raw_O1.jsonl`, `outputs/contam_raw_O2.jsonl`;
- `contam_outputs_freeze.sha256`.
