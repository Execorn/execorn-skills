# execorn-skills

Harness-agnostic collection of engineering, research, design, and quantitative finance agent skills plus portable MCP server configurations. Skills tightly coupled to a specific agent runtime (such as Gemini/Antigravity-only subagent, compaction, or installer workflows) are excluded.

## Structure

```text
execorn-skills/
├── global/        # Portable global skills (from ~/.gemini/config/skills, ~/.agents/skills, context7)
├── derivatives/   # Quantitative finance & GPU engineering skills (from derivatives/.agents/skills)
└── mcp/           # Sanitized MCP configs, Fedora build/install guide, and lazy C stdio proxy
```

## Global Skills (`global/`)

| Skill | Summary |
| :--- | :--- |
| [`benchmark`](global/benchmark/) | Empirical hardware telemetry and ad-hoc stress-test harnesses |
| [`context7-mcp`](global/context7-mcp/) | Up-to-date library/framework documentation lookup via Context7 MCP |
| [`find-skills`](global/find-skills/) | Discover and install skills from the open agent skills ecosystem |
| [`git-vcs`](global/git-vcs/) | Pre-commit gates, atomic commits, CI verification, and merge conflict resolution |
| [`humanize-writing`](global/humanize-writing/) | Editorial rewrite workflow for natural, human-sounding prose |
| [`peer-review`](global/peer-review/) | Evidence-bounded scientific manuscript peer-review and claim-evidence audits |
| [`product-spec`](global/product-spec/) | Product specs (PRDs), JTBD use cases, and goal contracts |
| [`quant-analyst`](global/quant-analyst/) | Financial modeling, strategy backtesting, risk metrics, and portfolio optimization |
| [`readme-writer`](global/readme-writer/) | Structured software `README.md` authoring and revision |
| [`software-engineering`](global/software-engineering/) | Domain router for architecture, debugging, TDD, code review, and ML engineering |
| [`statistical-analysis`](global/statistical-analysis/) | Statistical test selection, assumption checks, effect sizes, power, and Bayesian analysis |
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

## MCP Configurations & Fedora Setup (`mcp/`)

See [`mcp/README.md`](mcp/README.md) for full Fedora package prerequisites, per-server installation/build steps, environment variable setup, cross-harness adaptation (Claude Code, Codex CLI, Cursor, OpenCode, Gemini CLI), and the optional C lazy-spawn proxy:

- [`mcp/mcp_config.example.json`](mcp/mcp_config.example.json) — Portable JSON config (`mcpServers`)
- [`mcp/codex_config.example.toml`](mcp/codex_config.example.toml) — OpenAI Codex CLI TOML config
- [`mcp/.env.example`](mcp/.env.example) — Secret/API-key environment template
- [`mcp/proxy/lazy_mcp_proxy.c`](mcp/proxy/lazy_mcp_proxy.c) — Portable C stdio lazy-loading MCP proxy

## Installation

Copy individual skills or folders into your agent harness skill directory (e.g., `~/.agents/skills/`, `~/.claude/skills/`, or a project's `.agents/skills/`):

```bash
# Install global skills
cp -a global/* ~/.agents/skills/

# Install project-specific skills into a workspace
cp -a derivatives/* /path/to/workspace/.agents/skills/
```
