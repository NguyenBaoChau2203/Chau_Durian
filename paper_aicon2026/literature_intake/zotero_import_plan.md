# Zotero Import Plan

Do not add papers automatically. This is the manual import order and cleanup checklist.

## Target Collections

| Collection | Use |
|---|---|
| `AICON2026/Leakage and grouped validation` | Group-aware validation, subject/identity confounding, segmented-window leakage. |
| `AICON2026/SMOTE and fold-safe resampling` | SMOTE foundations and resampling-inside-folds evidence. |
| `AICON2026/Durian acoustic prior work` | Durian knocking, striking, vibration, or acoustic ML papers. |
| `AICON2026/Wavelet acoustic features` | DWT/wavelet acoustic or vibration feature extraction. |
| `AICON2026/NDT fruit assessment` | General non-destructive fruit quality/ripeness context and non-acoustic durian NDT. |
| `AICON2026/Acoustic fruit assessment` | Non-durian fruit acoustic/vibration assessment. |

## Pre-Import Checks

1. Resolve C006 DOI conflict before import: verify the IEEE DOI for Kharamat et al. 2020.
2. Decide whether C032 is needed as older durian force-vibration/ultrasonic context.
3. Keep ResearchGate, YouTube, Medium, Reddit, StackExchange, MathWorks, and metadata pages out of final Zotero collections unless only stored in a private "support only" folder.

## Top 15 Papers To Add First

| Rank | ID | BibTeX key | Target collection | Import note |
|---:|---|---|---|---|
| 1 | C016 | hammerla2015stick | AICON2026/Leakage and grouped validation | Key citation for similarity bias in segmented sensor CV. |
| 2 | C018 | brookshire2024data | AICON2026/Leakage and grouped validation | Strong segment-level leakage analogy. |
| 3 | C024 | santos2018crossvalidation | AICON2026/SMOTE and fold-safe resampling | Main fold-safe oversampling citation. |
| 4 | C025 | demircioglu2024applying | AICON2026/SMOTE and fold-safe resampling | Recent oversampling-before-CV bias citation. |
| 5 | C022 | chawla2002smote | AICON2026/SMOTE and fold-safe resampling | Original SMOTE citation. |
| 6 | C012 | chen2018watermelon | AICON2026/Wavelet acoustic features | Most direct DWT/acoustic fruit precedent. |
| 7 | C013 | chen2021nondestructive | AICON2026/Wavelet acoustic features | Acoustic fruit screening with wavelet methods. |
| 8 | C005 | phoophuangpairoj2014ngram | AICON2026/Durian acoustic prior work | Early durian striking-sound recognition. |
| 9 | C006 | kharamat2020durian | AICON2026/Durian acoustic prior work | Add after IEEE DOI is verified. |
| 10 | C007 | nguyen2025machine | AICON2026/Durian acoustic prior work | Recent durian acoustic ML system. |
| 11 | C026 | orkweha2025rfaconvkan | AICON2026/Durian acoustic prior work | Recent durian knocking deep-learning comparator. |
| 12 | C027 | phoophuangpairoj2014hmm | AICON2026/Durian acoustic prior work | Early HMM durian striking-sound paper. |
| 13 | C003 | timkhum2012nondestructive | AICON2026/NDT fruit assessment | Durian-specific optical NDT contrast. |
| 14 | C004 | ditcharoen2023improving | AICON2026/NDT fruit assessment | Durian NIR maturity classification. |
| 15 | C001 | li2018advances | AICON2026/NDT fruit assessment | General NDT review for opening context. |

## Import Hygiene

- Prefer DOI import or publisher pages.
- For DOI-free rows, do not infer a DOI during import. Leave DOI blank until verified from the publisher record.
- Keep `candidate_papers_master.md` as the authority for current action/status.
- After import, update `Zotero status` from `not_added` to `added_pending_metadata_check` or `added_verified`.
