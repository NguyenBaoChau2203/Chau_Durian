---
description: Audit DurianSoundAI paper-code alignment and reproducibility without editing files
allowed-tools: Read, Glob, Grep, Bash
---

Read `AGENTS.md` first. Audit `paper_aicon2026/latex/main.tex` (or the paper path in `$ARGUMENTS`) against the current extractor, advanced trainer, evaluation utilities, inference demo, configs, tests, and saved metadata.

Work read-only. Prioritize group semantics, split integrity, training-only model selection, holdout reuse, feature/schema parity, artifact immutability, dependency/version capture, config-to-code drift, path casing, and window-versus-signal metrics. Mark legacy scripts as legacy rather than treating them as the report pipeline.

Do not change the paper or code, run full training, add citations, invent metadata, or claim fruit/field/device/session robustness. Report file-and-line evidence under exactly: `Must fix`, `Should fix`, `Can ignore`, and `Do not follow`.
