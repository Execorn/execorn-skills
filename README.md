# execorn-skills

Curated collection of Google Antigravity / Gemini agent skills organized into global engineering workflows and `derivatives` quantitative finance skills.

## Structure

```text
execorn-skills/
├── global/        # Global skills (sourced from ~/.gemini/config/skills)
└── derivatives/   # Quantitative finance & GPU engineering skills (sourced from derivatives/.agents/skills)
```

## Global Skills (`global/`)

| Skill | Summary |
| :--- | :--- |
| [`battle`](global/battle/) | Competing subagent implementations evaluated in isolated branched workspaces |
| [`benchmark`](global/benchmark/) | Empirical hardware telemetry and ad-hoc stress-test harnesses |
| [`compaction`](global/compaction/) | On-demand context compaction into durable artifacts |
| [`git-vcs`](global/git-vcs/) | Pre-commit gates, atomic commits, CI verification, and merge conflict resolution |
| [`humanize-writing`](global/humanize-writing/) | Editorial rewrite workflow for natural, human-sounding prose |
| [`owl`](global/owl/) | Decoupled investigation and code-synthesis pipeline |
| [`product-spec`](global/product-spec/) | Product specs (PRDs), JTBD use cases, and `/goal` contracts |
| [`readme-writer`](global/readme-writer/) | Structured software `README.md` authoring and revision |
| [`skill-install`](global/skill-install/) | Skill installation, migration, and two-tier routing audit |
| [`software-engineering`](global/software-engineering/) | Domain router for architecture, debugging, TDD, code review, and ML engineering |
| [`spec-swarm`](global/spec-swarm/) | Multi-agent research and engineering swarm for full specifications |
| [`ui-ux-pro-max`](global/ui-ux-pro-max/) | Design-system generator, UI/UX intelligence, and visual asset suite |
| [`writing-code-comments`](global/writing-code-comments/) | High-signal code comment gating and diff hygiene |

## Derivatives Project Skills (`derivatives/`)

| Skill | Summary |
| :--- | :--- |
| [`agno-basket-pricing`](derivatives/agno-basket-pricing/) | Equivariant Graph Neural Operator (EGNO) for multi-asset basket pricing |
| [`architecting-neural-operators`](derivatives/architecting-neural-operators/) | FNO, EGNO, and Signature SDE architectures for derivatives |
| [`auditing-model-risk-sr26-2`](derivatives/auditing-model-risk-sr26-2/) | Institutional MRM auditing under SR 26-2 and SR 11-7 |
| [`differentiable-dxva-hedging`](derivatives/differentiable-dxva-hedging/) | End-to-end differentiable pricing, calibration, and D-XVA deep hedging |
| [`fno-surrogate-trainer`](derivatives/fno-surrogate-trainer/) | FNO training with Sobolev H1 loss, Greek matching, and active learning |
| [`gpu-kernel-fusion-cudagraphs`](derivatives/gpu-kernel-fusion-cudagraphs/) | Triton kernel fusion, `torch.compile`, SoA layout, and CUDA Graphs |
| [`grey-bergomi-cuda-simulation`](derivatives/grey-bergomi-cuda-simulation/) | GPU Grey Rough Bergomi simulation and joint SPX+VIX calibration |
| [`mckean-vlasov-particle-calibration`](derivatives/mckean-vlasov-particle-calibration/) | Particle calibration of McKean-Vlasov Local Stochastic Volatility |
| [`mining-quant-literature`](derivatives/mining-quant-literature/) | Quantitative finance literature ingestion and knowledge graph extraction |
| [`model-risk-sr26-2`](derivatives/model-risk-sr26-2/) | PSI drift tracking, Mahalanobis OOD detection, and deterministic fallbacks |
| [`physics-informed-meta-fno`](derivatives/physics-informed-meta-fno/) | Physics-Informed Meta-Learning FNO for crisis adaptation |
| [`pivot-implied-vol-solver`](derivatives/pivot-implied-vol-solver/) | Differentiable PIVOT implied volatility solver |
| [`pricing-autocall-structures`](derivatives/pricing-autocall-structures/) | Pricing, calibration, and risk management for autocallable structures |
| [`quant-deep-learning`](derivatives/quant-deep-learning/) | Deep learning runbook for neural operators, deep hedging, and no-arbitrage |
| [`quant-math-hardening`](derivatives/quant-math-hardening/) | Durrleman clamping, `float64` precision layers, and no-arbitrage projections |
| [`quant-research-pipeline`](derivatives/quant-research-pipeline/) | Autonomous scientific research pipeline with symbolic and numerical verification |
| [`streaming-dashboard-opt`](derivatives/streaming-dashboard-opt/) | ConflatedQueue backpressure, Streamlit fragments, and WebGL surface decimation |
| [`sympy`](derivatives/sympy/) | Symbolic mathematics and code generation with SymPy |
| [`tensorrt-engine-optimization`](derivatives/tensorrt-engine-optimization/) | TensorRT compilation, ONNX export, and FP16 tensor core acceleration |
| [`uncertainty-and-units`](derivatives/uncertainty-and-units/) | Dimensional analysis and Gaussian error propagation with Pint and Uncertainties |
| [`verifying-symbolic-sdes`](derivatives/verifying-symbolic-sdes/) | Formal and symbolic SDE verification via Wolfram Engine, SymPy, and Lean 4 |

## Installation

Copy individual skills or folders into your Antigravity global or project skill directory:

```bash
# Install global skills
cp -a global/* ~/.gemini/config/skills/

# Install project-specific skills into a workspace
cp -a derivatives/* /path/to/workspace/.agents/skills/
```
