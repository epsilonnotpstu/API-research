# Task P09: verify how the manuscript characterises each cited work

Working directory `research/`. Manuscript: `10_paper/journal/manuscript/R1_emse.md`; references: `10_paper/journal/manuscript/NEW_REFERENCES.md` (30 new entries; existence was checked via Crossref, but several characterisations are flagged ⚠️) and `10_paper/references.bib` (older keys).

## Do
For **every** citation in the manuscript (each `[Key]` occurrence), find the sentence that cites it and check that the claim attributed to the work is accurate, using the work's abstract/paper (web search/fetch: publisher pages, arXiv, Semantic Scholar, author pages; local PDFs under `paper/` if the key matches one there). Prioritise the ⚠️-flagged entries.

Write `10_paper/journal/manuscript/REFCHECK_P09.md`: table with key, manuscript section + quoted sentence, what the source actually says (short paraphrase + URL), verdict (`OK` / `OVERSTATED` / `WRONG` / `UNVERIFIABLE`), suggested corrected wording. Also list: (a) claims in the manuscript that need a citation but have none (the earlier author noted FDRRestTest, practitioner drift tools, "LLM test-amplification studies"), with up to 2 verified candidate references each (full metadata + DOI/URL), and (b) any important closely related work published 2024–2026 that a reviewer would expect (REST API testing with LLMs, spec–code inconsistency detection, LLM-as-annotator validity), verified to exist.

## Rules
- Only create `REFCHECK_P09.md`. Do not edit the manuscript. No git. Cite only works you have verified exist (give DOI or stable URL). Do not send any personal data or project-identifying text beyond paper titles in searches.
- Reply with verdict counts and the most important fixes.
