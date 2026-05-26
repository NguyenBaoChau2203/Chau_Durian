# TODO After Multi-Seed Full GPU Runs for AICON 2026 Paper

Project: **DurianSoundAI / Chau_Durian**  
Target venue: **EAI AICON 2026 — Track 4: AI in Signal Processing**  
Paper direction: **Leakage-aware acoustic signal processing using DWT-based feature engineering and group-aware machine-learning evaluation for non-destructive durian ripeness classification**

---

## 0. Current status

The project has completed full GPU multi-seed training runs using the leakage-aware pipeline:

```text
Raw CSV acoustic signals
-> 2048-sample windowing
-> DWT db2, 3 decomposition levels
-> 69 handcrafted acoustic features
-> feature whitelist
-> group-aware holdout split
-> StratifiedGroupKFold cross-validation
-> StandardScaler + SMOTE inside folds
-> RF / SVM-RBF / XGBoost comparison
-> best model selection by macro-F1
-> holdout evaluation
-> run history and audit metadata
```

Current important result:

```text
Across report-grade full GPU runs with multiple random states, XGBoost + SMOTE remains the best model.
```

Multi-seed random states already run:

```text
42, 2026, 2203, 1512, 999
```

---

## 1. Immediate cleanup after multi-seed runs

### 1.1 Restore default random state

Open:

```text
src/models/train_model_advanced.py
```

Make sure the default seed is restored:

```python
RANDOM_STATE = 42
```

Then commit:

```powershell
git add src/models/train_model_advanced.py
git commit -m "Restore default random_state 42 after multi-seed runs"
git push origin main
```

### 1.2 Verify GitHub run history

Run locally:

```powershell
cd D:\NguyenBaoChau_DurianSoundAI
Get-Content .\experiments\run_history\index.csv | Select-Object -Last 12
```

Confirm that the latest rows contain:

```text
random_state: 2026
random_state: 2203
random_state: 1512
random_state: 999
```

### 1.3 Check no uncommitted files remain

```powershell
git status
```

Expected:

```text
nothing to commit, working tree clean
```

---

## 2. Results table to prepare for the paper

Create a paper-ready table using the full GPU report-grade runs.

### 2.1 Multi-seed table

| Random state | Run type | Best model | Holdout Accuracy (%) | Holdout Macro-F1 (%) | CV Macro-F1 (%) | Report-grade |
|---:|---|---|---:|---:|---:|---|
| 42 | Full GPU | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | Yes |
| 2026 | Full GPU | XGBoost + SMOTE | 86.70 | 86.71 | 87.39 | Yes |
| 2203 | Full GPU | XGBoost + SMOTE | 89.43 | 89.39 | 86.66 | Yes |
| 1512 | Full GPU | XGBoost + SMOTE | 87.31 | 87.37 | 87.79 | Yes |
| 999 | Full GPU | XGBoost + SMOTE | 88.67 | 88.64 | 87.29 | Yes |

### 2.2 Aggregate summary

| Metric | Mean ± Std (%) | Min (%) | Max (%) |
|---|---:|---:|---:|
| Holdout Accuracy | 87.94 ± 1.10 | 86.70 | 89.43 |
| Holdout Macro-F1 | 87.96 ± 1.06 | 86.71 | 89.39 |
| CV Accuracy | 87.35 ± 0.43 | 86.66 | 87.79 |
| CV Macro-F1 | 87.34 ± 0.43 | 86.66 | 87.79 |

### 2.3 Safe interpretation

Use this interpretation:

```text
The multi-seed full GPU runs show that XGBoost with SMOTE is consistently selected as the best model under the group-aware evaluation protocol. Holdout macro-F1 varies from 86.71% to 89.39%, with a mean of 87.96 ± 1.06%. This indicates promising stability while also showing that group-aware holdout performance depends on the selected signal groups.
```

Avoid this interpretation:

```text
The model is production-ready.
The method solves durian ripeness classification.
The model generalizes to unseen fruits.
```

Preferred wording:

```text
The results indicate promising feasibility under the current dataset and leakage-aware evaluation protocol.
```

---

## 3. Paper sections to write next

Recommended writing order:

| Priority | Section | Status | Notes |
|---:|---|---|---|
| 1 | Methodology | TODO | Strongest section; write first. |
| 2 | Experiments | TODO | Include train/test split, CV protocol, models, metrics. |
| 3 | Results | TODO | Include model comparison and multi-seed table. |
| 4 | Robustness / Ablation | TODO | Include normalization and clipping analysis. |
| 5 | Limitations | TODO | Must be honest and precise. |
| 6 | Related Work | TODO | Needs real citations from Zotero / Semantic Scholar / PaperQA2. |
| 7 | Introduction | TODO | Write after contribution is clear. |
| 8 | Abstract | TODO | Write last. |
| 9 | Conclusion | TODO | Short and careful. |

---

## 4. Section-by-section content checklist

### 4.1 Methodology

Must include:

- Raw CSV acoustic signal input.
- 2048-sample windowing.
- DWT using db2 wavelet with 3 decomposition levels.
- Coefficient bands: cA3, cD3, cD2, cD1.
- 69 features:
  - 5 raw-domain features.
  - 60 DWT coefficient statistics.
  - 4 energy-ratio features.
- Feature whitelist to remove metadata leakage.
- Group-aware holdout split.
- StratifiedGroupKFold on training set.
- StandardScaler and SMOTE applied only inside folds.

Key sentence:

```text
DWT is used to decompose each acoustic window into multi-resolution coefficient bands, and handcrafted statistics are then computed from these coefficients to form the final feature vector. The DWT itself does not directly produce 69 features; the features are derived from raw-domain and wavelet-domain statistics.
```

### 4.2 Experiments

Must include:

- Dataset size: 52,320 windows.
- Number of groups: 545 groups.
- Train split: 41,856 windows / 436 groups.
- Test split: 10,464 windows / 109 groups.
- Classes: Xanh, Chín, Vừa chín.
- Models: RF, SVM-RBF, XGBoost.
- Model selection metric: macro-F1.
- Evaluation protocol: group-aware holdout + StratifiedGroupKFold.
- Report-grade runs only used for final paper claims.

### 4.3 Results

Must include:

- Main result: XGBoost + SMOTE is consistently best.
- Holdout macro-F1 around 87–88%.
- Multi-seed mean ± std.
- Clarify that full GPU means GPU is used for XGBoost; RF/SVM/preprocessing remain CPU-based.

Suggested paragraph:

```text
Across five report-grade full GPU runs with random states 42, 2026, 2203, 1512, and 999, XGBoost with SMOTE was consistently selected as the best-performing model. The holdout macro-F1 achieved 87.96 ± 1.06%, while the cross-validation macro-F1 achieved 87.34 ± 0.43%. The moderate variation in holdout performance suggests that group-aware holdout evaluation is sensitive to the selected signal groups, reinforcing the importance of repeated-seed reporting.
```

### 4.4 Robustness and ablation

Include normalization ablation:

| Configuration | Result |
|---|---:|
| Original features | 84.09% |
| Remove DC | 84.01% |
| RMS normalization | 80.54% |
| Peak normalization | 79.79% |
| 23 amplitude-independent features | 77.96% |

Interpretation:

```text
The model uses amplitude and energy information. This information is useful for classification but also introduces sensitivity to tapping force and acquisition conditions.
```

Include clipping analysis:

| Class | Clipping ratio |
|---|---:|
| Xanh | 1.46% |
| Chín | 13.11% |
| Vừa chín | 9.79% |

Interpretation:

```text
Clipping is not uniformly distributed across classes, so signal quality should be controlled in future data collection.
```

### 4.5 Limitations

Must include:

1. Current group_id may represent source_file + source_column rather than confirmed physical fruit_id.
2. Avoid saying unseen fruits; say unseen groups/signals.
3. Dataset is provided/lab-like and not yet cross-session or field validated.
4. Model depends partly on amplitude/tapping force.
5. Clipping distribution is class-imbalanced.
6. More cross-device, cross-session, and field experiments are needed.

Safe limitation sentence:

```text
Although the group-aware protocol reduces window-level leakage, the current group identifiers may not correspond to confirmed physical fruit identities. Therefore, the reported holdout performance should be interpreted as generalization to unseen signal groups rather than conclusively to unseen fruits.
```

---

## 5. AI tools and research-writing workflow

Do not install everything at once. Use tools by stage.

### 5.1 Immediate tools to use now

| Tool | Purpose | Priority | Notes |
|---|---|---:|---|
| Zotero | Manage real papers and citations | High | Create collection `DurianSoundAI_AICON2026`. |
| Better BibTeX for Zotero | Export stable BibTeX keys | High | Needed for Overleaf / LaTeX. |
| Semantic Scholar / Google Scholar | Find real related work | High | Use for acoustic fruit, DWT, ML leakage. |
| ChatGPT / Claude | Draft paper sections | High | Must provide exact project facts and safe claims. |
| Overleaf | Build LaTeX paper | High | Use Springer/LNCS-like template if required. |

### 5.2 Useful but optional tools

| Tool | Purpose | When to use |
|---|---|---|
| PaperQA2 | Literature Q&A with citations | When enough PDFs are collected. |
| Elicit | Fast related-work discovery | Before writing Related Work. |
| Zotero MCP | Connect Zotero to Claude/Cursor | Useful if using Claude Desktop/Cursor deeply. |
| PaperDebugger | Overleaf editing/debugging | Use after LaTeX draft exists. |
| ai-peer-review | Red-team paper claims | Use after full draft exists. |
| AI-research-feedback | Review paper + code consistency | Use before giving final version to teacher. |
| nano-scientist | Draft scaffold generation | Optional; use carefully, not as final author. |
| AutoResearchClaw | Heavy autonomous research pipeline | Not recommended now unless doing future automation. |

### 5.3 Recommended workflow

```text
Zotero + Better BibTeX
-> collect real papers and BibTeX
-> ChatGPT/Claude drafts sections with project facts
-> Overleaf assembles LaTeX manuscript
-> PaperQA2/Elicit strengthens Related Work
-> ai-peer-review / AI-research-feedback checks claims, leakage, and code-paper consistency
```

---

## 6. Related work search queries

Use these queries in Google Scholar / Semantic Scholar / Elicit:

```text
acoustic signal processing fruit ripeness classification machine learning
non-destructive fruit ripeness classification acoustic tapping
wavelet transform acoustic signal classification fruit quality
DWT feature extraction acoustic signal machine learning
impact acoustic response fruit maturity classification
machine learning data leakage cross validation grouped data windows
grouped cross validation signal windows data leakage machine learning
SMOTE inside cross validation data leakage imbalanced learning
StratifiedGroupKFold machine learning grouped data evaluation
```

Specific related domains to include:

- Fruit ripeness / maturity using acoustic or impact signals.
- Non-destructive fruit quality assessment.
- DWT / wavelet features for transient acoustic signals.
- Machine learning evaluation leakage in windowed signal datasets.
- Group-aware cross-validation and grouped holdout evaluation.

---

## 7. Files to prepare in the repo

Create or update these files:

```text
paper_aicon2026/
├── TODO_AFTER_MULTI_SEED_RUNS.md
├── paper_outline.md
├── claims_checklist.md
├── related_work_notes.md
├── results_summary.md
├── references.bib
└── latex/
    ├── main.tex
    └── sections/
        ├── 01_introduction.tex
        ├── 02_related_work.tex
        ├── 03_methodology.tex
        ├── 04_experiments.tex
        ├── 05_results.tex
        ├── 06_limitations.tex
        └── 07_conclusion.tex
```

---

## 8. Claims checklist before sending to teacher

Before sending the draft, verify these statements:

| Claim | Allowed? | Notes |
|---|---|---|
| We propose a DWT-based acoustic signal processing pipeline. | Yes | Safe. |
| We extract 69 acoustic features from raw and DWT-domain statistics. | Yes | Safe. |
| We compare RF, SVM-RBF, and XGBoost. | Yes | Safe. |
| We use group-aware holdout and StratifiedGroupKFold to reduce leakage. | Yes | Safe. |
| XGBoost + SMOTE is consistently best across report-grade multi-seed runs. | Yes | Supported by current run history. |
| The system is production-ready. | No | Overclaim. |
| The method solves durian ripeness classification. | No | Overclaim. |
| The model generalizes to unseen fruits. | Avoid | Use unseen groups/signals unless fruit_id is confirmed. |
| The pipeline eliminates all leakage risk. | No | Say reduces window-level leakage. |

---

## 9. Final deliverables for teacher review

Minimum deliverables:

1. Paper draft PDF or Word.
2. One-page summary in Vietnamese for teacher.
3. Table of multi-seed results.
4. Pipeline figure.
5. Feature engineering explanation.
6. Limitation section.
7. GitHub link to run history.

Optional but useful:

1. Related work table.
2. Confusion matrix figure.
3. Feature importance figure.
4. Normalization ablation table.
5. Clipping analysis table.

---

## 10. Next action list

### Must do now

- [ ] Restore `RANDOM_STATE = 42` if not already restored.
- [ ] Push final multi-seed run history to GitHub.
- [ ] Create `results_summary.md` from run history.
- [ ] Create `paper_outline.md`.
- [ ] Start writing Methodology.
- [ ] Start writing Experiments and Results.

### Must do before teacher review

- [ ] Prepare one-page Vietnamese summary.
- [ ] Prepare English abstract draft.
- [ ] Prepare limitation section.
- [ ] Prepare results table with mean ± std.
- [ ] Check all claims against the claims checklist.

### Can do after teacher review

- [ ] Improve Related Work.
- [ ] Build Overleaf/LNCS manuscript.
- [ ] Add BibTeX references.
- [ ] Use ai-peer-review or AI-research-feedback for red-team review.
- [ ] Improve figures and captions.
