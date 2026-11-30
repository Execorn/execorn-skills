---
name: ui-ux-pro-max
description: >-
  UI/UX design intelligence, searchable design-system generator, and visual asset
  suite for web, mobile, and desktop. Activate when designing, building, reviewing,
  or polishing UIs, HTML/SVG diagrams, design systems/tokens, Tailwind/shadcn
  baselines, accessibility/Web Interface Guidelines, animations, charts, brand
  identity, logos, banners, or HTML/PPTX/PDF slides.
---

# UI/UX Pro Max — Design Intelligence & Visual Suite

Searchable local UI/UX intelligence database (80 styles, 192 product palettes & reasoning profiles, 74 font pairings, 120 UX guidelines, 105 icons, 17 GSAP presets, 25 chart types, and 22 stacks) plus 11 specialized design sub-skills.

## 1. Sub-Skills Router (Two-Tier Lazy Loading)

For specialized creative, diagramming, auditing, or implementation workflows, read the corresponding sub-skill on demand (paths relative to `~/.gemini/config/skills/ui-ux-pro-max/`):

<!-- SUBSKILLS_START -->
| Domain / Workflow | Sub-Skill Path | Scope |
| :--- | :--- | :--- |
| **Tailwind + shadcn/ui Implementation** | [`subskills/ui-styling/SKILL.md`](./subskills/ui-styling/SKILL.md) | Radix/shadcn components, Tailwind v4 utilities, responsive/dark-mode patterns, canvas layouts |
| **Tailwind & React Baseline Constraints** | [`subskills/baseline-ui/SKILL.md`](./subskills/baseline-ui/SKILL.md) | Opinionated anti-slop rules for animation timing (`<=200ms`), `h-dvh`, `tabular-nums`, `Base UI`/`Radix` a11y, and zero-gradient guardrails |
| **UI Polish & Screenshot Iteration** | [`subskills/ui-polish/SKILL.md`](./subskills/ui-polish/SKILL.md) | Visual quick-fixes, screenshot-grounded aesthetic iteration, 5-question direction lock, app-shell/dashboard layout discipline |
| **Web Interface Guidelines Audit** | [`subskills/web-design-guidelines/SKILL.md`](./subskills/web-design-guidelines/SKILL.md) | Offline Vercel Web Interface Guidelines audit (`file:line` report across focus, forms, touch, CLS, motion, dark mode) |
| **Technical & Product Diagrams (HTML/SVG)** | [`subskills/diagram-design/SKILL.md`](./subskills/diagram-design/SKILL.md) | 14 diagram types (architecture, sequence, state, ER, flowchart, swimlane, quadrant, etc.) as standalone HTML+SVG on a 4px grid |
| **Design Tokens & Specs** | [`subskills/design-system/SKILL.md`](./subskills/design-system/SKILL.md) | 3-layer token architecture (`primitive -> semantic -> component`), CSS variables, spacing/type scales |
| **Brand Identity & Voice** | [`subskills/brand/SKILL.md`](./subskills/brand/SKILL.md) | Brand voice, messaging frameworks, style guides, asset validation |
| **Logos, CIP Mockups, SVG Icons & Social** | [`subskills/design/SKILL.md`](./subskills/design/SKILL.md) | Logo search/generation, corporate identity (CIP) mockups, SVG icon generation, social media photos |
| **Banners & Hero Visuals** | [`subskills/banner-design/SKILL.md`](./subskills/banner-design/SKILL.md) | Social covers, display ads, website heroes, print banners (22 art styles) |
| **HTML & Chart.js Presentations** | [`subskills/slides/SKILL.md`](./subskills/slides/SKILL.md) | Strategic HTML slide decks, Chart.js data visualization, copywriting formulas |
| **Editable HTML-to-PPTX & Vector PDF Export** | [`subskills/html-to-pptx/SKILL.md`](./subskills/html-to-pptx/SKILL.md) | Convert HTML/CSS/JS slides into native editable `.pptx` with embedded `.ttf` fonts, SVG diagrams, and bidirectional PPTX text sync |
<!-- SUBSKILLS_END -->

---

## 2. Core UI/UX Rule Categories by Priority

Follow priority `1 -> 10` when evaluating or designing interfaces. Read [`references/quick-reference.md`](./references/quick-reference.md) on demand for all 120 UX guidelines, and [`references/pro-rules.md`](./references/pro-rules.md) for native/mobile polish and pre-delivery checklists.

| Priority | Category | Impact | Domain | Key Checks (Must Have) | Anti-Patterns (Avoid) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Accessibility | CRITICAL | `ux` | Contrast 4.5:1, Alt text, Keyboard nav, Aria-labels | Removing focus rings, Icon-only buttons without labels |
| 2 | Touch & Interaction | CRITICAL | `ux` | Min size 44×44px, 8px+ spacing, Loading feedback | Reliance on hover only, Instant state changes (0ms) |
| 3 | Performance | HIGH | `ux` | WebP/AVIF, Lazy loading, Reserve space (`CLS < 0.1`) | Layout thrashing, Cumulative Layout Shift |
| 4 | Style Selection | HIGH | `style`, `product` | Match product type, Consistency, SVG icons (no emoji) | Mixing flat & skeuomorphic randomly, Emoji as icons |
| 5 | Layout & Responsive | HIGH | `ux` | Mobile-first breakpoints, Viewport meta, No horizontal scroll | Horizontal scroll, Fixed px container widths, Disable zoom |
| 6 | Typography & Color | MEDIUM | `typography`, `color` | Base 16px, Line-height 1.5, Semantic color tokens | Text < 12px body, Gray-on-gray, Raw hex in components |
| 7 | Animation | MEDIUM | `ux`, `gsap` | Context-aware timing, Motion conveys meaning, Spatial continuity | One duration for every transition, Animating width/height, No reduced-motion |
| 8 | Forms & Feedback | MEDIUM | `ux` | Visible labels, Error near field, Helper text, Progressive disclosure | Placeholder-only label, Errors only at top, Overwhelm upfront |
| 9 | Navigation Patterns | HIGH | `ux` | Predictable back, Bottom nav <= 5, Deep linking | Overloaded nav, Broken back behavior, No deep links |
| 10 | Charts & Data | LOW | `chart` | Legends, Tooltips, Accessible colors | Relying on color alone to convey meaning |

---

## 3. Running the Local Search Engine

Always invoke `search.py` using its full path:

```bash
python3 ~/.gemini/config/skills/ui-ux-pro-max/scripts/search.py "<query>" --domain <domain>
```

### Query Contract
Choose the smallest search mode that fits the request:
1. **New project/page or system-wide visual direction** -> `--design-system`
2. **Targeted concern or component bug** -> `--domain <domain>`
3. **Known implementation stack** -> `--stack <stack>`

Build each query around **one dominant intent** using **2–5 meaningful terms**. Retry once with a narrower phrase or explicit `--domain` / `--stack` if output is empty or off-topic; never fabricate database matches.

* **Accessibility queries**: Search observable outcome terms first (`"error summary validation" --domain ux`, `"focus not obscured" --domain ux`, `"icon button accessible label" --domain icons`), then stack.
* **Text-layout / compact-component bugs**: Search semantic UX outcome first (`"orphan heading line balance" --domain ux`, `"badge chip label wraps" --domain ux`), then stack (`"chip badge overflow nowrap" --stack html-tailwind`).
* **Right-to-Left (RTL)**: Add `--rtl` or `--rtl=full` to `style` and `product` searches for Arabic, Hebrew, Persian, or Urdu UIs.

### Step 1: Analyze Requirements & Detect Stack
Extract product type, audience/context, style keywords, and **detect the stack from project files** (`package.json`, `pubspec.yaml`, `Package.swift`, `composer.json`) rather than assuming a default.

### Step 2: Generate Design System (Required for New Pages/Projects)
```bash
python3 ~/.gemini/config/skills/ui-ux-pro-max/scripts/search.py "<product_type> <industry> <keywords>" --design-system [-p "Project Name"]
```

* **Optional Design Dials (`1-10`)**: Append `--variance <1-10>` (minimal -> asymmetric/bento), `--motion <1-10>` (subtle -> GSAP choreography), `--density <1-10>` (spacious marketing -> dense dashboard).
* **Persist Design System (`MASTER.md` + page overrides)**:
  ```bash
  python3 ~/.gemini/config/skills/ui-ux-pro-max/scripts/search.py "<query>" --design-system --persist -p "Project Name" --output-dir "<project-root>" [--page "dashboard"]
  ```
  Reads/writes `design-system/<project-slug>/MASTER.md` and `pages/<page>.md`. Never pass `--force` to overwrite an existing `MASTER.md` without user approval.
* **Output Formats**: `-f ascii` (default), `-f markdown`, or `--json`.

### Step 3: Domain Searches
```bash
python3 ~/.gemini/config/skills/ui-ux-pro-max/scripts/search.py "<keyword>" --domain <domain> [-n <max_results>]
```
* **Domains**: `product`, `style`, `color`, `typography`, `google-fonts`, `chart`, `ux`, `landing`, `icons`, `gsap`, `react`, `web`.

### Step 4: Stack Guidelines
```bash
python3 ~/.gemini/config/skills/ui-ux-pro-max/scripts/search.py "<keyword>" --stack <stack>
```
* **Available Stacks**: `react`, `nextjs`, `vue`, `svelte`, `astro`, `nuxtjs`, `nuxt-ui`, `angular`, `laravel`, `swiftui`, `react-native`, `flutter`, `jetpack-compose`, `html-tailwind`, `shadcn`, `threejs`, `javafx`, `wpf`, `winui`, `avalonia`, `uno`, `uwp`.
