---
name: web-design-guidelines
description: >-
  Reviews UI code for Vercel Web Interface Guidelines compliance (accessibility,
  focus states, forms, animation, typography, images, performance, navigation,
  touch, and dark mode). Activate when asked to review UI code, audit UX/a11y,
  or check a site against web interface best practices.
---

# Web Interface Guidelines Audit (`web-design-guidelines`)

Review UI code files for compliance with the Vercel Web Interface Guidelines.

## Workflow

1. Read the vendored offline rules in [`references/web-interface-guidelines.md`](references/web-interface-guidelines.md).
2. Read the target UI files using `read_file` (or discover them with `fd` / `rg` if a directory or pattern was given).
3. Check the code against every applicable rule in `references/web-interface-guidelines.md`.
4. Output findings in the terse `file:line` format specified in the guidelines.
