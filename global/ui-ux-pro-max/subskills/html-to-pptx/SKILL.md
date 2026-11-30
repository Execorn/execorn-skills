---
name: html-to-pptx
description: >-
  Convert HTML/CSS/JS slide decks into 100% native, editable 16:9 PowerPoint
  (.pptx) and vector PDF files with embedded TrueType fonts, exact line-wrap
  parity, native SVG diagrams, and bidirectional PPTX-to-HTML text sync.
---

# Editable HTML/CSS/JS to PowerPoint (`.pptx`) & Vector PDF Converter

Convert web-based HTML/CSS/JS presentations into native, editable PowerPoint (`.pptx`) presentations where every heading, paragraph, quote, badge, list item, caption, and SVG diagram is a selectable PowerPoint shape at exact computed browser coordinates.

## 1. Core Pipeline & Bundled Script

Run the bundled converter script using `uv`:

```bash
uv run --with playwright --with python-pptx python3 \
  ~/.gemini/config/skills/ui-ux-pro-max/subskills/html-to-pptx/scripts/export_editable_pptx.py \
  --html /path/to/index.html \
  --out /path/to/presentation.pptx \
  --fonts-dir /path/to/fonts
```

To diff a user-edited `.pptx` against a baseline `.pptx` (extracting only word/text changes per slide without copying broken styles):

```bash
uv run --with python-pptx python3 \
  ~/.gemini/config/skills/ui-ux-pro-max/subskills/html-to-pptx/scripts/export_editable_pptx.py \
  --diff-old /path/to/baseline.pptx \
  --diff-new /path/to/edited.pptx
```

To produce a selectable, searchable vector PDF matching the `.pptx`:

```bash
soffice --headless --convert-to pdf --outdir /path/to/out /path/to/presentation.pptx
```

*(Never overwrite an editable `.pptx` with flat screenshot slides from `PIL` or `add_picture`.)*

## 2. Ten Mandatory Layout & OpenXML Invariants

When customizing DOM extraction or fixing visual discrepancies between Chromium and PowerPoint/LibreOffice Impress, enforce these 10 invariants:

1. **Coordinate & Typography Scaling (`1920×1080 px` -> `960×540 pt`)**:
   - Launch headless Chromium at `viewport={"width": 1920, "height": 1080}`, `device_scale_factor=2`.
   - Set `prs.slide_width = Inches(13.333333)` (`960 pt`) and `prs.slide_height = Inches(7.5)` (`540 pt`).
   - Convert coordinates with `px_to_pt(px) = Pt(px * 0.5)`, font sizes with `Pt(round(font_size_px * 0.48, 1))`, and line spacing with `Pt(round(line_height_px * 0.485, 1))`.
2. **Multi-Line vs. Single-Line & Centered Width Calculation**:
   - Compute `rRect = range.getBoundingClientRect()` over each inline run group and `lhPx = parseFloat(cs.lineHeight) || (fontSize * 1.3)`.
   - Detect wrapped text via `isMultiLine = (rRect.height > lhPx * 1.45)`.
   - If `isMultiLine || textAlign === 'center'`, set `boxW = rRect.width` (and `noExtraPad = true` for `isMultiLine`) so wrapped lines break at identical words and centered single-line titles stay centered over `[rRect.left, rRect.right]`.
   - If single-line left-aligned (`!isMultiLine && textAlign === 'left'`), set `boxW = Math.max(rRect.width, contentRight - boxX)` + `5px` buffer so slightly wider OpenXML font metrics never force an unwanted wrap.
3. **Inline Run Grouping (`<strong>`, `<em>`, `<span>`, `<br>`)**:
   - Group consecutive inline child nodes into one PowerPoint text frame with multiple runs so bold/italic/colored spans flow naturally in a single paragraph without colliding boxes.
   - Trim leading spaces on the first run, trailing spaces on the last run, and spaces adjacent to `<br>`. Apply CSS `text-transform: uppercase` in JS before emitting run text.
4. **Font Weight Mapping (`SemiBold` / `Medium`) & Character Spacing (`spc`)**:
   - Map `font-weight: 600` (non-italic) to `<Family> SemiBold` with `font.bold = False`, and `500` to `<Family> Medium` with `font.bold = False`. Use `font.bold = True` only for `>= 700` or italic bolds.
   - Map `letter-spacing` (`px > 0.1`) to OpenXML `rPr.set("spc", str(int(round(letter_spacing_px * 0.48 * 100))))`.
5. **Portable TrueType Font Embedding (`ppt/fonts/*.fntdata`)**:
   - Embed static `.ttf` files (from Google Fonts `google/fonts` GitHub repo; never variable fonts) into `ppt/fonts/font1..N.fntdata`.
   - Register `<Default Extension="fntdata" ContentType="application/x-fontdata"/>` in `[Content_Types].xml`, add font relationships in `ppt/_rels/presentation.xml.rels`, and inject `<p:embeddedFontLst>` + `embedTrueTypeFonts="1"` into `ppt/presentation.xml`.
   - Always strip `type="screen4x3"` from `<p:sldSz>` in `ppt/presentation.xml` when modifying XML so PowerPoint/Impress keeps 16:9 widescreen dimensions.
6. **Multi-Frame Artwork Capture Without Baked-In Captions**:
   - Before screenshotting `.art-frame` elements, hide overlaid `.art-caption`, interactive buttons, and SVG callout `<g>` groups (`visibility = 'hidden'`).
   - Loop over all `.art-frame` locators on the active slide (`page.locator(".slide.active .art-frame").nth(i).screenshot()`), insert each as a separate picture, restore visibility, and walk `.art-caption` to emit native editable caption shapes and text on top.
   - For full-length vertical statues or full-wall frescoes (`.art-frame.contain-art`), add bottom padding (`padding-bottom: 6.8vh`) or right-align a compact `.art-caption` so the caption bar never covers the bottom of the artwork.
7. **Theme Shadow Stripping & RGBA Background Blending**:
   - Call `disable_shadow(sp)` on every shape, text box, and connector (`<a:effectRef idx="0"/>` and empty `<a:effectLst/>` in `p:spPr`).
   - Alpha-blend `rgba(r, g, b, a)` fills and strokes against the slide background RGB so semi-transparent cards match the browser appearance without OpenXML transparency artifacts.
8. **CSS Borders & Pseudo-Elements**:
   - Render `.quote-box` `border-left` (`>= 2.5px`) as a dedicated thin accent rectangle on the left edge.
   - Prepend list markers (`◆  `) as a styled first run on `<li>` elements whose markers come from `::before`.
9. **Native Editable SVG Diagrams**:
   - Convert SVG `<line>`, `<rect>`, and `<text>` into native connectors, rounded rectangles, and text boxes using the SVG `viewBox` scale (`svgScale = Math.min(svgRect.width / vb.width, svgRect.height / vb.height)`).
   - For `rotate(-90)` or `rotate(90)` SVG `<text>`, swap `unrot_w = h + 40` and `unrot_h = w + 12` around center `(cx, cy)` before setting `tx.rotation = rot`.
10. **Visual Verification & Bidirectional Content Sync**:
    - Render the output `.pptx` via `soffice --headless --convert-to pdf` + `pdftoppm -png -r 135` and visually inspect modified slides with `read_file`.
    - When syncing manual user edits from an edited `.pptx` back into `slides.js`/`index.html`, run `--diff-old` / `--diff-new` to inspect exact paragraph diffs per slide, apply only word/text changes to `slides.js`, and regenerate the clean `.pptx` and `.pdf`.
