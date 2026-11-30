---
name: quant-research-pipeline
description: >-
  Universal autonomous scientific research pipeline for Antigravity:
  multi-source literature discovery (arXiv across STEM, OpenAlex, Semantic Scholar, Zotero),
  empirical grounding (OpenBB, FRED, SEC EDGAR), formal mathematical verification
  (local Wolfram Engine), numerical audit (BrainyCalc), adversarial peer review,
  and actionable architecture-mapped implementation blueprints (applied to projects like deepvol).
---

# Universal Scientific & Quantitative Research Pipeline

This skill governs the systematic, full-cycle discovery, formal verification, empirical auditing, and engineering translation of scientific research papers across STEM domains (Applied Mathematics, Computational Physics, Machine Learning, Quantitative Finance, Scientific Computing) into production codebases (such as `/home/execorn/programming/derivatives`).

---

## 1. Pipeline Architecture Overview

```
[ Research Topic / Paper ID / Hypothesis ]
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ STAGE 1: Multi-Source Literature & Empirical Discovery      │
│  - Academic Repositories: arXiv (all domains), OpenAlex     │
│  - Citation & Intent Graph: Semantic Scholar MCP            │
│  - Reference & Personal Corpus: Zotero MCP, local PDFs      │
│  - Empirical & Market Data: OpenBB, FRED, SEC EDGAR         │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ STAGE 2: Deep Ingestion & Mathematical Formulation          │
│  - PDF layout-aware text extraction (pdftotext)             │
│  - Formalize continuous & discrete operators, SDEs, PDEs    │
│  - Loss functionals (Sobolev norms, physics residuals)      │
│  - Algorithmic scaling & complexity analysis                │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ STAGE 3: Symbolic Verification & Adversarial Audit          │
│  - Wolfram Engine MCP (WolframLanguageEvaluator):            │
│      Symbolic calculus, differential equations, generators  │
│  - BrainyCalc MCP:                                          │
│      Deterministic bounds, parameter domains, condition #s  │
│  - Adversarial Peer Review:                                 │
│      Leakage, non-conservation, stability edge cases       │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ STAGE 4: Scientific Scoring & Rating Rubric (0–100)         │
│  - Theoretical Rigor & Well-Posedness (0–20)                │
│  - Numerical & Convergence Stability (0–20)                 │
│  - Computational & Hardware Efficiency (0–20)               │
│  - Empirical Evidence & Baseline Realism (0–20)             │
│  - Target Codebase Implementability (0–20)                  │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ STAGE 5: Implementation Blueprint & Deliverable Report      │
│  - Standardized Markdown Report in output articles folder   │
│  - Tensor contracts, PyTorch / CUDA pseudocode              │
│  - Target module integration mapping                        │
│  - Verification & unit test specifications                  │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Dual Operation Modes: Agent vs. CLI

This research pipeline can be executed in two complementary ways:

### Mode A: Interactive Agent Execution
Prompt Antigravity directly in chat:
> *"Run the research pipeline on arXiv paper 2505.08623 (or 'Neural Operator pricing under rough volatility')."*

The agent automatically executes each stage using its active MCP tools (`WolframLanguageEvaluator`, `brainycalc`, `semanticscholar`, `zotero`, `openbb`, `fred`) and skills.

### Mode B: Universal Command-Line Tool (`scientific-research-pipeline`)
Available anywhere on your system via PATH:
```bash
# 1. Search literature across arXiv and Semantic Scholar
scientific-research-pipeline search "Fourier Neural Operator pricing" --limit 5

# 2. Download paper PDF and parse structured sections
scientific-research-pipeline fetch 2505.08623 --output-dir ./articles

# 3. Perform symbolic checks with local Wolfram Engine
scientific-research-pipeline verify "Integrate[x^2 * Exp[-x], x]"
scientific-research-pipeline verify "DSolve[{y'[x] == a*y[x] + b, y[0] == 0}, y[x], x]"

# 4. Full end-to-end pipeline: search/fetch -> extract -> verify -> generate report
scientific-research-pipeline pipeline 2505.08623 --output-dir ./articles --project-context /home/execorn/programming/derivatives
```

---

## 3. Stage-by-Stage Operational Protocols

### Stage 1: Literature Discovery & Multi-Source Traversal
1. **Academic Discovery**:
   - Query **arXiv** (`literature-search-arxiv`): filter by relevant STEM category (e.g. `math.PR`, `cs.LG`, `physics.comp-ph`, `q-fin.PR`).
   - Query **OpenAlex** (`literature-search-openalex`): inspect citation volume, journal prestige, and institution affiliations.
   - Query **Semantic Scholar MCP**: filter by citation intent (differentiate papers that build upon the method from papers that merely cite it).
2. **Corpus & Local Verification**:
   - Query **Zotero MCP** (`zotero_search_items`) for existing papers and researcher notes.
   - Check local project articles: e.g. `/home/execorn/programming/derivatives/articles/`.
3. **Empirical Context**:
   - If empirical data is needed, query **OpenBB MCP** (market surfaces, option quotes) or **FRED MCP** (macroeconomic series, interest rates).

---

### Stage 2: Deep Ingestion & Mathematical Formalization
Extract and transcribe the mathematical foundations using clean KaTeX formatting:
- Continuous dynamics, boundary conditions, and governing operators.
- Discretization algorithms (e.g. Monte Carlo, Euler-Maruyama, finite difference, spectral Chebyshev/Fourier).
- Loss functions, regularization penalties, and Sobolev norms ($H^1, H^2$).
- Asymptotic regimes (small-time, large-strike, singular limits).

---

### Stage 3: Formal Verification & Adversarial Auditing
* **Wolfram Engine MCP (`WolframLanguageEvaluator`)**:
  Verify analytical claims, series expansions, infinitesimal generators, and PDE solutions directly against your local Wolfram Engine kernel.
* **BrainyCalc MCP**:
  Perform exact bounds checking, floating-point stability analysis, and parameter domain verification.
* **Adversarial Peer Review**:
  Audit the methodology for information leakage, lookahead bias in neural training, singularity divisions by zero, and unstated assumptions.

---

### Stage 4: Scientific Scoring Matrix (0–100)

Every research paper evaluated through the pipeline is graded against a standardized 5-pillar rubric:

| Dimension | Points (0–20) | Evaluation Criteria |
| :--- | :---: | :--- |
| **1. Theoretical Rigor** | `[ /20]` | Well-posedness, boundary conditions, consistency, formal proof validity. |
| **2. Numerical Stability** | `[ /20]` | Bounded gradients, condition numbers, absence of stiff explosion. |
| **3. Computational Efficiency** | `[ /20]` | Big-O scaling, GPU / tensor core acceleration potential, parallelism. |
| **4. Empirical Realism** | `[ /20]` | Robustness against real baseline data, handling of extreme regimes/outliers. |
| **5. Codebase Implementability** | `[ /20]` | Architectural fit, modularity, drop-in integration friction into target repo. |

**Verdict Scale**:
* **$\ge 85$**: **Tier 1 (Direct Implementation)** — Proceed with full integration into target codebase.
* **70–84**: **Tier 2 (Selective Adaptation)** — Extract key algorithms or mathematical formulas.
* **< 70**: **Tier 3 (Archive & Reference)** — Retain summary for context; reject direct implementation.

---

### Stage 5: Deliverable Implementation Report

Save the deliverable markdown report to:
`<output_dir>/<YYYYMMDD>_<paper_slug>_ANALYSIS.md`

The report must contain:
1. **Executive Summary & Scorecard** with clear verdict.
2. **Mathematical Formulation** in LaTeX.
3. **Symbolic Wolfram Proofs** validating core formulas.
4. **Adversarial Audit & Edge Cases**.
5. **Target Codebase Architecture Blueprint**:
   - Target files and functions in the project.
   - Tensor contracts (dimensions, types, memory layout).
   - PyTorch / CUDA kernel code skeleton.
   - Unit test specifications for automated validation.
