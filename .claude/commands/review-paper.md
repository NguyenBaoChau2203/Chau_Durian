---
description: Review the DurianSoundAI AICON manuscript without changing it
---

Review `paper_aicon2026/latex/main.tex` (or the path in `$ARGUMENTS`) and its included sections. Read `AGENTS.md` first and treat it as the claim-scope contract.

Work read-only. Do not edit the manuscript, add citations, invent acquisition metadata, or request new experiments unless a fatal scientific issue makes one unavoidable. Do not spawn review agents unless the user explicitly asks for a parallel review.

Check:

1. Claims against the current `source_file + source_column` group definition.
2. Leakage wording, fold-local preprocessing/SMOTE, and the repeatedly inspected holdout.
3. Paper-to-code numerical and protocol consistency.
4. Window-level metrics versus signal-level majority-vote inference.
5. Tables, figures, cross-references, terminology, grammar, and LaTeX consistency.

Report evidence with file and line references. Use exactly these sections: `Must fix`, `Should fix`, `Can ignore`, and `Do not follow`. Do not save a report unless the user requests a file.
