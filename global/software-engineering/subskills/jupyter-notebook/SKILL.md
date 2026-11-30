---
name: jupyter-notebook
description: >-
  Creates, scaffolds, edits, and executes reproducible Jupyter notebooks (`.ipynb`)
  using `uv` and Python 3.12+. Activate when creating ML experiments, exploratory
  data analysis notebooks, or step-by-step technical tutorials.
---

# Jupyter Notebook Workflow (`jupyter-notebook`)

Create clean, reproducible Jupyter notebooks (`.ipynb`) for ML experiments, exploratory analysis, and technical walkthroughs using the bundled templates and `new_notebook.py` scaffolder.

## 1. Decision Tree

* **Exploratory / Hypothesis-Driven / ML Experiment** -> Use `--kind experiment` and follow [`references/experiment-patterns.md`](./references/experiment-patterns.md).
* **Instructional / Walkthrough / Documentation** -> Use `--kind tutorial` and follow [`references/tutorial-patterns.md`](./references/tutorial-patterns.md).
* **Editing an Existing `.ipynb`** -> Preserve cell structure and intent; consult [`references/notebook-structure.md`](./references/notebook-structure.md) before editing raw JSON (or use the `antigravity-nb` MCP server tools if active).

## 2. Scaffolding a New Notebook

Never hand-write raw `.ipynb` JSON from scratch. Run the bundled standard-library scaffolder via `uv`:

```bash
uv run --python 3.12 python3 ~/.gemini/config/skills/software-engineering/subskills/jupyter-notebook/scripts/new_notebook.py \
  --kind experiment \
  --title "Ablation Study: Attention Bottleneck" \
  --out notebooks/ablation-attention.ipynb
```

Available `--kind` values:
* `experiment` (loads `assets/experiment-template.ipynb`)
* `tutorial` (loads `assets/tutorial-template.ipynb`)

## 3. Execution & Validation Workflow

1. **Keep Cells Focused & Deterministic**:
   * Pin random seeds (`torch.manual_seed`, `np.random.seed`) in the setup cell.
   * Keep each code cell focused on a single logical step with a short markdown header explaining the hypothesis or expected output.
   * Bound output size (print summary statistics/shapes rather than multi-megabyte tensor dumps).
2. **Headless Execution & Verification via `uv`**:
   Execute the notebook top-to-bottom headlessly to verify zero cell errors:
   ```bash
   uv run --with jupyter --with nbclient jupyter nbconvert \
     --to notebook --execute --inplace \
     --ExecutePreprocessor.timeout=600 \
     notebooks/ablation-attention.ipynb
   ```
3. **Final Quality Gate**:
   Review against [`references/quality-checklist.md`](./references/quality-checklist.md) before concluding.

## 4. Reference Map

* [`references/experiment-patterns.md`](./references/experiment-patterns.md) — ML/data experiment structure and reproducibility heuristics.
* [`references/tutorial-patterns.md`](./references/tutorial-patterns.md) — Tutorial progression and pedagogy flow.
* [`references/notebook-structure.md`](./references/notebook-structure.md) — `.ipynb` JSON schema and safe cell editing rules.
* [`references/quality-checklist.md`](./references/quality-checklist.md) — Pre-delivery notebook verification checklist.
