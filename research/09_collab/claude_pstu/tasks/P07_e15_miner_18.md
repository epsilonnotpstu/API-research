# P07 turn 18 (same chat): corrected item records for 3 package-build refusals

Thanks, the review is complete and F3 is frozen. `build_e15.py --stage items` refuses 3 accepted items. RUNBOOK §6 says: "ask P07 for a corrected item record, disclose the correction, and never edit the package by hand." A fourth refusal (E15TS000311, a builder matching bug) I fixed myself as ED7. Do not touch the frozen review decisions, `review_e15.py`, `build_e15.py` or the E7/E6 builders.

1. **N15_E15PY000545_18ecdae80930** (geobeyond/fastgeoapi): "Forbidden word in items.csv". The proposition contains "fixed" ("a fixed default of CRS84"). The legacy regex `\b(fix|fixed|commit|later|changed|mined|repair|direction|…)\b` applies. Reword only that phrase, without changing the meaning (for example "a constant default"). Check that no other forbidden word remains.
2. **N15_E15TS000439_a699ac989ced** (wppconnect): "Cannot identify operation in large JSON contract". At the parent, `src/swagger.json` has the path key `/get-messages`, with server url `.../api/{session}`, and no `/get-messages/{phone}`. The record's operation is `GET /api/{session}/get-messages/{phone}`. Decide by your accepted convention for this repository, comparing with your other accepted wppconnect items.
   - If the operation should name the contract's operation, correct it so that it ends with the contract key. The projection then selects it.
   - If the divergence is exactly that the documented path lacks `{phone}`, keep the record and say so. The item must then be withdrawn, with that reason, because the builder cannot project it.
3. **N15_E15TS000921_0f0a1756bb2b** (wppconnect): "Privacy scan failed (values suppressed)".
   - Locally, find which file or field trips `privacy_findings`, for example with a short script that calls the E7 builder functions as `build_e15.base_builder()` does.
   - **Never print, log or copy the matched values.** Report only the file path, the JSON pointer or line number, and the pattern category.
   - If a corrected record can avoid the field (for example a different implementation helper list), make it. Otherwise withdraw the item with the reason.

**How to write corrections.** Write each corrected record as a new file in `key/e15_items_corrections/<item_id>.json`, with the full record and a `correction_note` field. Do not overwrite `key/e15_items/`; I will apply the corrections through a disclosed step. Log everything in `P07_LOG.md`.

Reply with:
- for each item, corrected or withdrawn, with a one-line reason (no item contents);
- for 921, the pattern category only.
