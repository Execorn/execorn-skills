# Vercel Web Interface Guidelines (Offline Reference)

Review the target UI files against the rules below and report violations in terse `file:line` format.

## 1. Accessibility & Focus States
- **Keyboard Operability**: Every interactive element must be reachable via `Tab` and operable via `Enter` / `Space`. Never attach `onClick` to a non-interactive `<div` or `<span` without `role="button"`, `tabIndex={0}`, and keyboard event handlers; use `<button>` or `<a>` instead.
- **Visible Focus Ring**: Interactive elements must have a visible focus indicator (`:focus-visible`, `focus-visible:ring-*`). Never set `outline: none` or `outline-none` without providing a replacement `:focus-visible` ring.
- **Icon-Only Controls**: Every icon-only button or link must have an explicit `aria-label` (or `<span className="sr-only">`). Decorative SVGs inside labeled buttons must have `aria-hidden="true"`.
- **Semantic Landmarks & Headings**: Use `<main>`, `<nav>`, `<header>`, `<footer>`, `<section>` appropriately and maintain sequential heading levels (`h1` -> `h2` -> `h3`) without skipping levels for visual sizing.
- **Live Regions**: Dynamic status updates, toast alerts, and inline validation errors must be announced via `aria-live="polite"` or `role="status"` / `role="alert"`.

## 2. Forms & Inputs
- **Explicit Labels**: Every `<input>`, `<select>`, and `<textarea>` must be linked to a visible `<label htmlFor="...">` or `aria-label`. Placeholders are hints, not replacements for labels.
- **Input Types & Autocomplete**: Set accurate `type` (`email`, `tel`, `url`, `number`, `search`), `inputMode`, and `autoComplete` attributes on user-data inputs. Disable `autoCorrect` / `autoCapitalize` / `spellCheck` on usernames, emails, codes, and API keys.
- **Never Block Paste**: Never prevent `onPaste` on password, OTP, or text fields.
- **Submit & Disabled States**: Keep form inputs enabled until submission starts; disable or guard double-submission during inflight requests with a clear loading indicator that preserves button dimensions (no layout shift).
- **Inline Validation**: Show field-level errors adjacent to the offending input (`aria-invalid="true"`, `aria-describedby="<error-id>"`) and focus the first invalid field on submit failure.
- **Enter Key Submission**: Wrapping inputs in a `<form onSubmit={...}>` must allow submitting with `Enter`; `Cmd/Ctrl + Enter` should submit multi-line `<textarea>` fields.

## 3. Touch, Pointer & Viewport
- **Hit Targets**: Interactive touch targets must be at least `44x44px` (`min-h-11 min-w-11` or padded hit area) on mobile viewports.
- **Tap Delay & Highlight**: Use `touch-action: manipulation` on interactive controls and prevent accidental text selection (`select-none`) on buttons/tabs/draggables.
- **Dynamic Viewport Units**: Use `100dvh` (`h-dvh`, `min-h-dvh`) instead of `100vh` (`h-screen`) for full-height mobile layouts so mobile browser toolbars do not clip bottom controls.
- **Safe Areas**: Respect `env(safe-area-inset-*)` on fixed bottom bars, drawers, and full-bleed mobile headers.
- **Hover Guard**: Never rely solely on `:hover` to reveal critical actions; gate hover styles with `@media (hover: hover)` or ensure touch parity.

## 4. Typography & Content Resilience
- **Tabular Numbers**: Apply `font-variant-numeric: tabular-nums` (`tabular-nums`) to counters, prices, timers, table columns, and live metrics so digits do not jitter when values change.
- **Heading & Body Wrapping**: Use `text-wrap: balance` (`text-balance`) on multi-line headings and `text-wrap: pretty` (`text-pretty`) on body paragraphs.
- **Text Overflow & Flex Truncation**: Flex/Grid children containing dynamic user text must have `min-w-0` (`min-width: 0`) and `truncate` / `line-clamp-*` / `break-words` so long strings or URLs never break container layouts.
- **Correct Glyphs**: Use proper typographic ellipsis (`…`), curly quotes, and non-breaking spaces (`&nbsp;`) between numbers and units (`10 MB`, `120 ms`).
- **Minimum Mobile Font Size**: Inputs must use at least `16px` (`text-base`) on mobile viewports to prevent iOS Safari auto-zoom on focus.

## 5. Animation & Motion
- **Compositor-Only Properties**: Animate only `transform` and `opacity`. Never transition `width`, `height`, `top`, `left`, `margin`, `padding`, or `transition: all` (`transition-all`).
- **Reduced Motion**: Respect `@media (prefers-reduced-motion: reduce)` (`motion-reduce:*`) for all non-essential motion, parallax, and auto-playing transitions.
- **Micro-Interaction Speed**: UI feedback transitions (hover, press, menu open, popover) must stay fast (`120ms–200ms` with `ease-out`).

## 6. Images, Media & Layout Stability (CLS)
- **Explicit Dimensions**: Every `<img>`, `<video>`, and `<svg>` must declare explicit `width` and `height` (or `aspect-ratio`) to reserve layout space (`CLS < 0.1`).
- **Lazy vs. Priority Loading**: Below-the-fold images must use `loading="lazy"`; LCP hero images must use `fetchPriority="high"` / `loading="eager"` without `loading="lazy"`.
- **Skeleton Parity**: Loading skeletons must match the exact geometry of the loaded content to avoid layout jumps when data resolves.

## 7. Navigation, State & URLs
- **Links are `<a>`**: Any element that navigates to a URL must be an `<a href="...">` (or framework `<Link>`) so middle-click, `Cmd/Ctrl + Click`, and "Open in new tab" work natively.
- **URL State Sync**: Filters, pagination, active tabs, and search queries on primary views should sync with URL query parameters or hash state so deep links and browser Back/Forward work predictably.
- **Scroll Restoration & Modals**: Lock background body scroll (`overflow: hidden` / `overscroll-behavior: contain`) when modals or drawers are open, and restore focus to the trigger element on close.

## 8. Dark Mode & Theming
- **Color Scheme Declaration**: Set `color-scheme: dark` (or `light dark`) on `:root` / `<html>` so native scrollbars, form controls, and date pickers match the active theme.
- **Theme Color Meta**: Keep `<meta name="theme-color">` aligned with the page background in both light and dark modes.

---

## Output Format

Group findings by file. Use `file:line` format:

```text
src/components/SearchModal.tsx
  42:10  ✗ <div onClick> used as interactive control — replace with <button type="button">
  68:5   ✗ <input> missing explicit <label> or aria-label
  91:14  ✗ transition-all animates layout properties — use transition-colors or transition-transform
```
