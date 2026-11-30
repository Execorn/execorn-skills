# Portable MCP Server Setup & Fedora Installation Guide

Sanitized, harness-agnostic MCP server configurations and build/installation instructions covering all 20 portable MCP servers (excluding Antigravity-internal plugins such as `agy-fast`, `agy-hyper`, and `agy-memory`).

## Files in This Directory

| File | Purpose |
| :--- | :--- |
| [`mcp_config.example.json`](./mcp_config.example.json) | Standard JSON MCP config (`mcpServers`) for Claude Code, Cursor, Gemini CLI, OpenCode, etc. |
| [`codex_config.example.toml`](./codex_config.example.toml) | Equivalent TOML config (`[mcp_servers.*]`) for OpenAI Codex CLI (`~/.codex/config.toml`) |
| [`.env.example`](./.env.example) | Required API key and identity environment variable template (never commit `.env`) |
| [`proxy/lazy_mcp_proxy.c`](./proxy/lazy_mcp_proxy.c) | Optional C stdio JSON-RPC lazy-spawn proxy (caches `tools/list`, spawns servers on demand) |
| [`proxy/Makefile`](./proxy/Makefile) | Build and install targets for `lazy_mcp_proxy` |

---

## 1. Fedora Prerequisites (`dnf` + Toolchain)

Install system packages on Fedora:

```bash
sudo dnf install -y \
  git gcc make curl jq \
  ripgrep fd-find poppler-utils \
  python3 python3-pip \
  nodejs npm
```

### Python (`uv` / `uvx`)

Install `uv` (provides `uvx` and `uv tool` for isolated Python MCP servers):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Ensure `~/.local/bin` is on your `PATH` (for `uv`, `uvx`, `graphify-mcp`, `antigravity-nb`, `codegraph`):

```bash
export PATH="$HOME/.local/bin:$PATH"
```

### Node.js >= 22 (Required for `context-mode` / `node:sqlite`)

Check your Fedora Node.js version (`node --version`). If Fedora's `nodejs` package is `< 22`, install Node 22 via `fnm` or `nvm`:

```bash
curl -fsSL https://fnm.vercel.app/install | bash
fnm install 22 && fnm default 22
```

### Lean 4 Toolchain (Required only for `lean-lsp`)

```bash
curl https://elan.lean-lang.org/elan-init.sh -sSf | sh
```

---

## 2. Installing & Building Each MCP Server

### A. Zero-Build Python (`uvx`) & Node (`npx`) Servers

These run automatically via `uvx` / `npx` on first launch, or you can pre-warm their caches:

| MCP Name | Command / Package | Notes |
| :--- | :--- | :--- |
| `arxiv` | `uvx arxiv-mcp-server` | arXiv paper search, download, and section reading |
| `paper-search` | `uvx --with 'mcp<2' paper-search-mcp` | Multi-source search (arXiv, OpenAlex, Semantic Scholar, Crossref, SSRN, DBLP) |
| `scholar` | `uvx --with 'mcp<2' semanticscholar-mcp-server` | Semantic Scholar citation graph & author details |
| `zotero` | `uvx zotero-mcp` | Local (`ZOTERO_LOCAL=true` with Zotero desktop running) or remote API |
| `fred` | `uvx fred-mcp-server` | Federal Reserve Economic Data; requires `FRED_API_KEY` |
| `sec-edgar` | `uvx sec-edgar-mcp` | SEC XBRL filings; requires `SEC_EDGAR_USER_AGENT` |
| `openbb` | `uvx --from openbb-mcp-server openbb-mcp --transport stdio` | Equities, options, and macroeconomic data pipelines |
| `sympy-sandbox` | `uvx sym-mcp` | Symbolic calculus, algebra, and ODE/PDE solving |
| `lean-lsp` | `uvx lean-lsp-mcp` | Lean 4 LSP diagnostics, goal state, and proof verification |
| `crossref` | `npx -y @cyanheads/crossref-mcp-server` | Crossref DOI, work, journal, and reference lookup |
| `worldbank` | `npx -y worldbank-mcp` | World Bank country and economic/social indicators |
| `context-mode` | `npx -y context-mode` | SQLite FTS5 context compression (`node >= 22`); alt: [Domush/antigravity-plugin-context-mode](https://github.com/Domush/antigravity-plugin-context-mode) |

### B. Persistent Tool & Source Builds

#### 1. `graphify` (`graphifyy`)

```bash
uv tool install "graphifyy[mcp,pdf]"
# Exposes: ~/.local/bin/graphify and ~/.local/bin/graphify-mcp
```

#### 2. `jupyter-nb` (`Antigravity-Jupiter-Notebook-MCP`)

Standard FastMCP stdio server usable in any MCP harness:

```bash
uv tool install git+https://github.com/Ian747-tw/Antigravity-Jupiter-Notebook-MCP.git
# Exposes: ~/.local/bin/antigravity-nb
# Run as: antigravity-nb serve-agent --workspace-root /path/to/project
```

#### 3. `codegraph` (`@colbymchenry/codegraph`)

```bash
npm install -g @colbymchenry/codegraph
# Or clone and build from source:
# git clone https://github.com/colbymchenry/codegraph && cd codegraph && npm install && npm run build
# Run as: codegraph serve --mcp --no-telemetry
```

#### 4. `ai-humanizer` (`text2go/ai-humanizer-mcp-server`)

```bash
mkdir -p ~/.local/share/mcp-servers
git clone https://github.com/text2go/ai-humanizer-mcp-server ~/.local/share/mcp-servers/ai-humanizer-mcp-server
cd ~/.local/share/mcp-servers/ai-humanizer-mcp-server
npm install && npm run build
# Entrypoint: ~/.local/share/mcp-servers/ai-humanizer-mcp-server/build/index.js
```

#### 5. `wolfram` (Local Wolfram Engine)

1. Install Wolfram Engine for Linux (`/opt/WolframEngine/Executables/wolfram`) and activate a free developer license via `wolframscript -activate`.
2. Install the official MCP paclet once:
   ```bash
   /opt/WolframEngine/Executables/wolframscript -code 'PacletInstall["Wolfram/AgentTools"]'
   ```
3. Launch via stdio:
   ```bash
   /opt/WolframEngine/Executables/wolfram \
     -run '$HistoryLength=0; PacletSymbol["Wolfram/AgentTools","Wolfram`AgentTools`StartMCPServer"][]' \
     -noinit -noprompt
   ```

### C. Remote HTTP MCP Servers

| MCP Name | Endpoint | Auth / Notes |
| :--- | :--- | :--- |
| `context7` | `https://mcp.context7.com/mcp` | No auth required for basic usage; pairs with [`../global/context7-mcp`](../global/context7-mcp/) |
| `freestockmcp` | `https://freestockmcp.com/mcp` | No auth required |
| `kaggle` | `https://www.kaggle.com/mcp` | Requires `Authorization: Bearer ${KAGGLE_MCP_TOKEN}` |

---

## 3. Environment Variables & Secrets

Copy [`.env.example`](./.env.example) and export the variables in your shell (`~/.bashrc`, `~/.zshrc`) or pass them directly in your local (gitignored) harness config:

- `FRED_API_KEY`: Free key from https://fred.stlouisfed.org/docs/api/api_key.html
- `SEC_EDGAR_USER_AGENT`: Required by SEC EDGAR fair-access policy (e.g., `"ResearchAgent your.email@example.com"`)
- `KAGGLE_MCP_TOKEN`: API token from https://www.kaggle.com/settings
- `ZOTERO_LOCAL`: Set `"true"` when running Zotero desktop locally, or supply `ZOTERO_API_KEY` + `ZOTERO_LIBRARY_ID`

> Never commit populated API keys, bearer tokens, or personal emails inside `mcp_config.json` or `.env`.

---

## 4. Adapting to Different Agent Harnesses

### Claude Code

- Project-scoped: copy [`mcp_config.example.json`](./mcp_config.example.json) to `.mcp.json` in your repository root (keep only the servers you need for that repo, and substitute `${HOME}` if your harness does not expand `${HOME}` inside JSON args).
- User-scoped: add entries into `~/.claude.json` under `"mcpServers"`, or register individually via CLI:
  ```bash
  claude mcp add arxiv -- uvx arxiv-mcp-server
  claude mcp add --transport http context7 https://mcp.context7.com/mcp
  ```

### OpenAI Codex CLI

- Merge desired sections from [`codex_config.example.toml`](./codex_config.example.toml) into `~/.codex/config.toml`.
- Replace `<HOME>` and `<YOUR_*>` placeholders with literal values (Codex TOML uses `bearer_token_env_var` for bearer tokens like `KAGGLE_MCP_TOKEN`).

### Cursor / Windsurf / VS Code / Gemini CLI / Antigravity

- **Cursor**: `~/.cursor/mcp.json` (or `.cursor/mcp.json`) — uses the same `"mcpServers"` JSON schema as [`mcp_config.example.json`](./mcp_config.example.json).
- **Gemini CLI**: `~/.gemini/settings.json` under `"mcpServers"`.
- **Antigravity**: `~/.gemini/config/mcp_config.json`.
- **OpenCode**: `opencode.json` (`"mcp"` block with `"type": "local"` / `"command": [...]` or `"type": "remote"` / `"url": ...`).

> Note on `${workspaceFolder}` and `${HOME}`: Some harnesses (VS Code, Antigravity) expand `${workspaceFolder}` / `${HOME}`, while others (Codex TOML, some CLI runners) expect literal paths or `.`. Adjust `jupyter-nb`, `ai-humanizer`, and `wolfram` paths accordingly.

---

## 5. Optional: Compiling & Using `lazy_mcp_proxy`

If you configure 15–20+ stdio MCP servers, spawning all Python/Node processes at session startup consumes significant RAM and startup time. [`proxy/lazy_mcp_proxy.c`](./proxy/lazy_mcp_proxy.c) solves this by:

1. Answering `initialize`, `tools/list`, `resources/list`, and `prompts/list` immediately from cached JSON files in `$LAZY_MCP_BASE_DIR/cache/<name>.{init,tools,resources,prompts}` (defaults to `~/.local/share/lazy-mcp`).
2. Forking and executing `$LAZY_MCP_BASE_DIR/real/<name>` only when an actual tool/resource call arrives.
3. Terminating idle child processes after 10 minutes (`IDLE_TIMEOUT_MS = 600000`).

### Build & Install on Fedora

```bash
cd mcp/proxy
make
make install   # installs binary to ~/.local/bin/lazy_mcp_proxy
```

### Register a Server Behind the Proxy

1. Place the server launcher script at `~/.local/share/lazy-mcp/real/arxiv` (`chmod +x`):
   ```sh
   #!/bin/sh
   exec uvx arxiv-mcp-server "$@"
   ```
2. (Optional) Capture the server's `tools/list` JSON response once into `~/.local/share/lazy-mcp/cache/arxiv.tools` (and `.init`) so the harness sees all tools before spawning the server.
3. Point the harness config at `~/.local/bin/lazy_mcp_proxy` with `args: ["arxiv"]`.
