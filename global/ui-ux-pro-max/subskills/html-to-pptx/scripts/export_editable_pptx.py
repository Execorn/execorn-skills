#!/usr/bin/env python3
"""
Builds a 100% native, editable 16:9 PowerPoint (.pptx) directly from the live
Chromium DOM of an HTML/CSS/JS slide presentation, with optional TrueType font
embedding and bidirectional PPTX paragraph diffing.
"""

import argparse
import io
import re
import zipfile
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt

DEFAULT_SLIDE_BG_RGB = (244, 239, 230)  # #F4EFE6


def px_to_pt(px: float) -> Pt:
    """Convert 1920x1080 CSS pixel coordinate to 960x540 pt slide coordinate."""
    return Pt(float(px) * 0.5)


def blend_rgba(r: float, g: float, b: float, a: float, bg=DEFAULT_SLIDE_BG_RGB) -> RGBColor:
    """Alpha-blend an RGBA color onto the slide background."""
    a = max(0.0, min(1.0, float(a)))
    br = int(round(r * a + bg[0] * (1.0 - a)))
    bg_c = int(round(g * a + bg[1] * (1.0 - a)))
    bb = int(round(b * a + bg[2] * (1.0 - a)))
    return RGBColor(
        max(0, min(255, br)),
        max(0, min(255, bg_c)),
        max(0, min(255, bb)),
    )


def parse_color(css_color: str, bg=DEFAULT_SLIDE_BG_RGB) -> tuple[RGBColor, float]:
    """Return (RGBColor, alpha) from a CSS rgb()/rgba()/hex color string."""
    if not css_color or css_color == "none" or css_color == "transparent":
        return RGBColor(bg[0], bg[1], bg[2]), 0.0
    css_color = css_color.strip()
    if css_color.startswith("#"):
        h = css_color.lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if len(h) == 6:
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            return RGBColor(r, g, b), 1.0
    m = re.match(
        r"rgba?\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*,\s*([0-9.]+)(?:\s*[,/]\s*([0-9.]+))?\s*\)",
        css_color,
    )
    if m:
        r, g, b = float(m.group(1)), float(m.group(2)), float(m.group(3))
        a = float(m.group(4)) if m.group(4) is not None else 1.0
        return blend_rgba(r, g, b, a, bg), a
    return RGBColor(22, 20, 18), 1.0


def clean_font_family(css_font: str) -> str:
    """Extract primary font family name for PowerPoint."""
    if not css_font:
        return "Inter"
    first = css_font.split(",")[0].strip().strip("'\"")
    if "Cormorant" in first:
        return "Cormorant Garamond"
    if "Inter" in first:
        return "Inter"
    return first


JS_EXTRACT_SLIDE = """
() => {
  const slide = document.querySelector('.slide.active');
  if (!slide) return null;

  function isInlineElement(el) {
    if (!el || el.nodeType !== 1) return false;
    if (el.tagName === 'BR') return true;
    const disp = window.getComputedStyle(el).display;
    return disp === 'inline';
  }

  function hasVisibleText(node) {
    if (!node) return false;
    if (node.nodeType === 3) return node.textContent.trim().length > 0;
    if (node.nodeType === 1) {
      if (node.tagName === 'SVG' || node.tagName === 'BUTTON' || node.tagName === 'IMG') return false;
      return node.innerText && node.innerText.trim().length > 0;
    }
    return false;
  }

  function collectRuns(nodes, inheritedTransform) {
    const runs = [];
    function walk(n) {
      if (n.nodeType === 3) {
        let txt = n.textContent.replace(/\\s+/g, ' ');
        if (!txt) return;
        const parent = n.parentElement;
        const cs = window.getComputedStyle(parent);
        const tt = cs.textTransform || inheritedTransform || 'none';
        if (tt === 'uppercase') txt = txt.toUpperCase();
        runs.push({
          text: txt,
          fontFamily: cs.fontFamily,
          fontSize: parseFloat(cs.fontSize) || 16,
          fontWeight: parseInt(cs.fontWeight, 10) || 400,
          fontStyle: cs.fontStyle || 'normal',
          color: cs.color,
          letterSpacing: parseFloat(cs.letterSpacing) || 0
        });
      } else if (n.nodeType === 1) {
        if (n.tagName === 'BR') {
          runs.push({ text: '\\n', isBr: true });
          return;
        }
        for (const child of n.childNodes) {
          walk(child);
        }
      }
    }
    for (const n of nodes) walk(n);
    while (runs.length > 0 && !runs[0].isBr) {
      runs[0].text = runs[0].text.replace(/^\\s+/, '');
      if (runs[0].text === '') runs.shift();
      else break;
    }
    while (runs.length > 0 && !runs[runs.length - 1].isBr) {
      const last = runs[runs.length - 1];
      last.text = last.text.replace(/\\s+$/, '');
      if (last.text === '') runs.pop();
      else break;
    }
    for (let i = 0; i < runs.length; i++) {
      if (runs[i].isBr) {
        if (i > 0 && runs[i - 1].text) runs[i - 1].text = runs[i - 1].text.replace(/\\s+$/, '');
        if (i + 1 < runs.length && runs[i + 1].text) runs[i + 1].text = runs[i + 1].text.replace(/^\\s+/, '');
      }
    }
    return runs;
  }

  const shapes = [];
  const texts = [];
  const artFrames = [];
  const svgItems = [];

  function processSvg(svgEl) {
    const svgId = svgEl.id || '';
    const svgRect = svgEl.getBoundingClientRect();
    const vb = svgEl.viewBox && svgEl.viewBox.baseVal ? svgEl.viewBox.baseVal : { width: svgRect.width, height: svgRect.height };
    const scaleX = svgRect.width / (vb.width || svgRect.width || 600);
    const scaleY = svgRect.height / (vb.height || svgRect.height || 500);
    const svgScale = Math.min(scaleX, scaleY);
    const offsetX = svgRect.left + (svgRect.width - (vb.width || 600) * svgScale) / 2;
    const offsetY = svgRect.top + (svgRect.height - (vb.height || 500) * svgScale) / 2;

    const root = (svgId === 'brainSvgOverlay') ? svgEl.querySelector('g') : svgEl;
    if (!root) return;

    for (const el of root.querySelectorAll('line, rect, circle, text')) {
      const tag = el.tagName.toLowerCase();
      const r = el.getBoundingClientRect();
      if (r.width === 0 && r.height === 0) continue;

      if (tag === 'line') {
        const x1 = offsetX + parseFloat(el.getAttribute('x1') || 0) * svgScale;
        const y1 = offsetY + parseFloat(el.getAttribute('y1') || 0) * svgScale;
        const x2 = offsetX + parseFloat(el.getAttribute('x2') || 0) * svgScale;
        const y2 = offsetY + parseFloat(el.getAttribute('y2') || 0) * svgScale;
        svgItems.push({
          kind: 'line',
          x1, y1, x2, y2,
          stroke: el.getAttribute('stroke') || '#B85638',
          strokeOpacity: parseFloat(el.getAttribute('stroke-opacity') || '1'),
          strokeWidth: parseFloat(el.getAttribute('stroke-width') || '1.5') * svgScale,
          dashArray: el.getAttribute('stroke-dasharray') || ''
        });
      } else if (tag === 'rect') {
        if (!el.getAttribute('stroke') && (el.getAttribute('fill') || '').startsWith('url(')) continue;
        svgItems.push({
          kind: 'rect',
          x: r.left,
          y: r.top,
          w: r.width,
          h: r.height,
          rx: parseFloat(el.getAttribute('rx') || '0') * svgScale,
          fill: el.getAttribute('fill') || '#FFFDF9',
          stroke: el.getAttribute('stroke') || 'none',
          strokeOpacity: parseFloat(el.getAttribute('stroke-opacity') || '1'),
          strokeWidth: parseFloat(el.getAttribute('stroke-width') || '1.5') * svgScale,
          dashArray: el.getAttribute('stroke-dasharray') || ''
        });
      } else if (tag === 'text') {
        const cs = window.getComputedStyle(el);
        const tf = el.getAttribute('transform') || '';
        let rotation = 0;
        if (tf.includes('rotate(-90')) rotation = -90;
        else if (tf.includes('rotate(90')) rotation = 90;
        const rawFontPx = parseFloat(el.getAttribute('font-size') || cs.fontSize || '14');
        svgItems.push({
          kind: 'text',
          x: r.left,
          y: r.top,
          w: r.width,
          h: r.height,
          text: el.textContent.trim(),
          fill: el.getAttribute('fill') || cs.fill || '#161412',
          fontFamily: el.getAttribute('font-family') || cs.fontFamily || 'Inter',
          fontSize: rawFontPx * svgScale,
          fontWeight: parseInt(el.getAttribute('font-weight') || cs.fontWeight || '600', 10),
          rotation
        });
      }
    }
  }

  function walkElement(el) {
    if (!el || el.nodeType !== 1) return;
    if (el.classList.contains('brain-toggle-btn')) return;

    const cs = window.getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return;

    const rect = el.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return;

    if (el.classList.contains('art-frame')) {
      const hasImg = !!el.querySelector('img');
      const svgEl = el.querySelector('svg');
      if (!hasImg && svgEl) {
        shapes.push({
          type: 'box',
          x: rect.left,
          y: rect.top,
          w: rect.width,
          h: rect.height,
          bgColor: cs.backgroundColor,
          borderColor: cs.borderTopColor,
          borderWidth: parseFloat(cs.borderTopWidth) || 1,
          borderRadius: parseFloat(cs.borderTopLeftRadius) || 16,
          borderLeftWidth: 0,
          borderBottomOnly: false
        });
        processSvg(svgEl);
        return;
      } else if (hasImg) {
        artFrames.push({
          x: rect.left,
          y: rect.top,
          w: rect.width,
          h: rect.height
        });
        if (svgEl) processSvg(svgEl);
        const cap = el.querySelector('.art-caption');
        if (cap) walkElement(cap);
        return;
      }
    }

    if (el.tagName === 'SVG') {
      processSvg(el);
      return;
    }
    if (el.tagName === 'IMG') return;

    if (!el.classList.contains('slide')) {
      const bg = cs.backgroundColor;
      const hasBg = bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent';
      const bt = parseFloat(cs.borderTopWidth) || 0;
      const bb = parseFloat(cs.borderBottomWidth) || 0;
      const bl = parseFloat(cs.borderLeftWidth) || 0;
      const br = parseFloat(cs.borderRightWidth) || 0;
      const radius = parseFloat(cs.borderTopLeftRadius) || 0;

      if (hasBg || bt > 0 || bb > 0 || bl > 0) {
        const borderBottomOnly = (!hasBg && bt === 0 && bl === 0 && br === 0 && bb > 0);
        shapes.push({
          type: borderBottomOnly ? 'hline' : 'box',
          x: rect.left,
          y: rect.top,
          w: rect.width,
          h: rect.height,
          bgColor: hasBg ? bg : 'transparent',
          borderColor: (bt > 0 ? cs.borderTopColor : (bb > 0 ? cs.borderBottomColor : cs.borderLeftColor)),
          borderWidth: Math.max(bt, br),
          borderRadius: radius,
          borderLeftWidth: (bl >= 2.5 && bt === 0) ? bl : 0,
          borderLeftColor: cs.borderLeftColor,
          borderBottomWidth: (bb > 0 && bt === 0 && hasBg) ? bb : 0,
          borderBottomColor: cs.borderBottomColor
        });
      }
    }

    const padR = parseFloat(cs.paddingRight) || 0;
    const contentRight = rect.right - padR;

    let inlineGroup = [];
    function flushInlineGroup() {
      if (inlineGroup.length === 0) return;
      const hasText = inlineGroup.some(hasVisibleText);
      if (!hasText) {
        inlineGroup = [];
        return;
      }
      const runs = collectRuns(inlineGroup, cs.textTransform);
      if (runs.length > 0) {
        const range = document.createRange();
        range.setStartBefore(inlineGroup[0]);
        range.setEndAfter(inlineGroup[inlineGroup.length - 1]);
        const rRect = range.getBoundingClientRect();
        if (rRect.width > 0 && rRect.height > 0) {
          const isListItem = (el.tagName === 'LI' && el.parentElement && el.parentElement.classList.contains('diptych-list'));
          if (isListItem) {
            runs.unshift({
              text: '◆  ',
              fontFamily: 'Inter',
              fontSize: Math.round((runs[0].fontSize || 20) * 0.78),
              fontWeight: 700,
              fontStyle: 'normal',
              color: 'rgb(184, 86, 56)',
              letterSpacing: 0
            });
          }
          const textAlign = cs.textAlign || 'left';
          const isSingleCenteredBadge = (
            el.classList.contains('insight-icon') ||
            el.classList.contains('psych-tag')
          );
          const isArtCaptionTitle = el.classList.contains('art-caption-title');
          const isArtCaptionYear = el.classList.contains('art-caption-year');
          let boxX = isListItem ? rect.left : (isSingleCenteredBadge ? rect.left : rRect.left);
          let boxY = isSingleCenteredBadge ? rect.top : rRect.top;
          const lhPx = parseFloat(cs.lineHeight) || (runs[0].fontSize * 1.3);
          const isMultiLine = (rRect.height > lhPx * 1.45);
          let boxW = isSingleCenteredBadge
            ? rect.width
            : ((isMultiLine || textAlign === 'center')
                ? (isListItem ? (rRect.right - rect.left) : rRect.width)
                : Math.max(rRect.width, contentRight - (isListItem ? rect.left : rRect.left)));
          let boxH = isSingleCenteredBadge ? rect.height : rRect.height;
          let finalAlign = isSingleCenteredBadge ? 'center' : textAlign;
          let finalVAlign = isSingleCenteredBadge ? 'middle' : 'top';

          let noExtraPad = isMultiLine && !isSingleCenteredBadge;
          if ((isArtCaptionTitle || isArtCaptionYear) && el.parentElement) {
            const pRect = el.parentElement.getBoundingClientRect();
            boxY = pRect.top;
            boxH = pRect.height;
            finalVAlign = 'middle';
            if (isArtCaptionTitle) {
              noExtraPad = true;
              const yearEl = el.parentElement.querySelector('.art-caption-year');
              if (yearEl) {
                const yRect = yearEl.getBoundingClientRect();
                boxW = Math.max(80, yRect.left - 18 - boxX);
              } else {
                boxW = rRect.width + 20;
              }
              runs.forEach(r => { r.fontSize = (r.fontSize || 18) * 0.94; });
            } else if (isArtCaptionYear) {
              finalAlign = 'right';
              runs.forEach(r => { r.fontSize = (r.fontSize || 15) * 0.95; });
            }
          }

          texts.push({
            x: boxX,
            y: boxY,
            w: boxW,
            h: boxH,
            noExtraPad,
            textAlign: finalAlign,
            vAlign: finalVAlign,
            lineHeightPx: parseFloat(cs.lineHeight) || (runs[0].fontSize * 1.3),
            runs
          });
        }
      }
      inlineGroup = [];
    }

    for (const child of el.childNodes) {
      if (child.nodeType === 3) {
        inlineGroup.push(child);
      } else if (child.nodeType === 1) {
        if (isInlineElement(child)) {
          inlineGroup.push(child);
        } else {
          flushInlineGroup();
          walkElement(child);
        }
      }
    }
    flushInlineGroup();
  }

  walkElement(slide);
  return { shapes, texts, artFrames, svgItems };
}
"""


def disable_shadow(sp):
    """Completely disable OpenXML theme effectRef shadows on shapes & connectors."""
    try:
        sp.shadow.inherit = False
    except Exception:
        pass
    el = sp._element
    style = el.find(qn("p:style"))
    if style is not None:
        eff = style.find(qn("a:effectRef"))
        if eff is not None:
            eff.set("idx", "0")
    spPr = el.find(qn("p:spPr"))
    if spPr is not None and spPr.find(qn("a:effectLst")) is None:
        spPr.append(parse_xml(f"<a:effectLst {nsdecls('a')}/>"))


def style_run_font(run, font_family_raw: str, font_size_px: float, font_weight: int, font_style: str, color_css: str, letter_spacing_px: float = 0.0, bg=DEFAULT_SLIDE_BG_RGB):
    """Apply exact font family, weight, size, color, and OpenXML character spacing."""
    font = run.font
    family = clean_font_family(font_family_raw)
    w = int(font_weight or 400)
    is_italic = (font_style == "italic")

    if family == "Cormorant Garamond":
        if w == 600 and not is_italic:
            font.name = "Cormorant Garamond SemiBold"
            font.bold = False
        elif w == 500 and not is_italic:
            font.name = "Cormorant Garamond Medium"
            font.bold = False
        else:
            font.name = "Cormorant Garamond"
            font.bold = (w >= 600)
    else:
        if w == 600 and not is_italic:
            font.name = "Inter SemiBold"
            font.bold = False
        elif w == 500 and not is_italic:
            font.name = "Inter Medium"
            font.bold = False
        else:
            font.name = "Inter"
            font.bold = (w >= 600)

    font.italic = is_italic
    font.size = Pt(round(float(font_size_px) * 0.48, 1))
    rgb, _ = parse_color(color_css, bg=bg)
    font.color.rgb = rgb

    rPr = run._r.get_or_add_rPr()
    if letter_spacing_px and float(letter_spacing_px) > 0.1:
        spc_val = int(round(float(letter_spacing_px) * 0.48 * 100))
        rPr.set("spc", str(spc_val))
    latin = rPr.find(qn("a:latin"))
    if latin is not None:
        latin.set("pitchFamily", "18" if "Cormorant" in family else "34")


def add_box_shape(pptx_slide, sh: dict, bg=DEFAULT_SLIDE_BG_RGB):
    """Add a native PowerPoint vector shape (rectangle, rounded rectangle, oval, or line)."""
    x, y, w, h = sh["x"], sh["y"], sh["w"], sh["h"]
    if sh["type"] == "hline":
        conn = pptx_slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT,
            px_to_pt(x),
            px_to_pt(y + h),
            px_to_pt(x + w),
            px_to_pt(y + h),
        )
        disable_shadow(conn)
        b_rgb, _ = parse_color(sh["borderColor"], bg=bg)
        conn.line.color.rgb = b_rgb
        conn.line.width = Pt(max(0.75, sh["borderWidth"] * 0.5))
        return

    radius = sh.get("borderRadius", 0.0)
    min_dim = max(1.0, min(w, h))
    if radius >= min_dim * 0.45 and abs(w - h) <= 6.0:
        shape_type = MSO_SHAPE.OVAL
    elif radius > 1.0:
        shape_type = MSO_SHAPE.ROUNDED_RECTANGLE
    else:
        shape_type = MSO_SHAPE.RECTANGLE

    sp = pptx_slide.shapes.add_shape(
        shape_type, px_to_pt(x), px_to_pt(y), px_to_pt(w), px_to_pt(h)
    )
    disable_shadow(sp)

    if shape_type == MSO_SHAPE.ROUNDED_RECTANGLE and len(sp.adjustments) > 0:
        sp.adjustments[0] = min(0.5, max(0.02, radius / min_dim))

    bg_rgb, bg_a = parse_color(sh.get("bgColor", "transparent"), bg=bg)
    if bg_a > 0.01:
        sp.fill.solid()
        sp.fill.fore_color.rgb = bg_rgb
    else:
        sp.fill.background()

    bw = sh.get("borderWidth", 0.0)
    b_rgb, b_a = parse_color(sh.get("borderColor", "transparent"), bg=bg)
    if bw > 0 and b_a > 0.01:
        sp.line.color.rgb = b_rgb
        sp.line.width = Pt(max(0.75, bw * 0.5))
    else:
        sp.line.fill.background()

    blw = sh.get("borderLeftWidth", 0.0)
    if blw >= 2.0:
        bl_rgb, _ = parse_color(sh.get("borderLeftColor", "#B85638"), bg=bg)
        bar = pptx_slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            px_to_pt(x),
            px_to_pt(y),
            px_to_pt(max(4.0, blw)),
            px_to_pt(h),
        )
        disable_shadow(bar)
        bar.fill.solid()
        bar.fill.fore_color.rgb = bl_rgb
        bar.line.fill.background()


def add_text_box(pptx_slide, tb: dict, bg=DEFAULT_SLIDE_BG_RGB):
    """Add a native, selectable PowerPoint text box with styled runs."""
    runs = tb.get("runs", [])
    if not runs:
        return

    x, y, w, h = tb["x"], tb["y"], tb["w"], tb["h"]
    align_str = tb.get("textAlign", "left")
    v_align = tb.get("vAlign", "top")

    if tb.get("noExtraPad"):
        box_x = x
        box_w = w
    elif align_str == "center":
        pad_x = 24.0
        box_x = x - pad_x / 2.0
        box_w = w + pad_x
    elif align_str in ("right", "end"):
        pad_x = 24.0
        box_x = x - pad_x
        box_w = w + pad_x
    else:
        box_x = x
        box_w = w + 5.0

    if v_align == "middle":
        box_y = y
        box_h = h
    else:
        box_y = y - 2.0
        box_h = h + 6.0

    tx_box = pptx_slide.shapes.add_textbox(
        px_to_pt(box_x), px_to_pt(box_y), px_to_pt(box_w), px_to_pt(box_h)
    )
    disable_shadow(tx_box)
    tf = tx_box.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(0)
    tf.margin_right = Pt(0)
    tf.margin_top = Pt(0)
    tf.margin_bottom = Pt(0)
    tf.vertical_anchor = (
        MSO_ANCHOR.MIDDLE if v_align == "middle" else MSO_ANCHOR.TOP
    )

    p = tf.paragraphs[0]
    if align_str == "center":
        p.alignment = PP_ALIGN.CENTER
    elif align_str in ("right", "end"):
        p.alignment = PP_ALIGN.RIGHT
    else:
        p.alignment = PP_ALIGN.LEFT

    first_font_px = next((r.get("fontSize", 16) for r in runs if not r.get("isBr")), 16)
    lh_px = tb.get("lineHeightPx", first_font_px * 1.3)
    p.line_spacing = Pt(round(float(lh_px) * 0.485, 1))

    for r_data in runs:
        if r_data.get("isBr"):
            run = p.add_run()
            run.text = "\n"
            continue
        txt = r_data.get("text", "")
        if not txt:
            continue
        run = p.add_run()
        run.text = txt
        style_run_font(
            run,
            r_data.get("fontFamily", "Inter"),
            r_data.get("fontSize", 16),
            r_data.get("fontWeight", 400),
            r_data.get("fontStyle", "normal"),
            r_data.get("color", "#161412"),
            r_data.get("letterSpacing", 0.0),
            bg=bg,
        )


def add_svg_items(pptx_slide, svg_items: list, bg=DEFAULT_SLIDE_BG_RGB):
    """Add native vector lines, rounded boxes, and editable labels for SVG diagrams."""
    for item in svg_items:
        kind = item["kind"]
        if kind == "line":
            conn = pptx_slide.shapes.add_connector(
                MSO_CONNECTOR.STRAIGHT,
                px_to_pt(item["x1"]),
                px_to_pt(item["y1"]),
                px_to_pt(item["x2"]),
                px_to_pt(item["y2"]),
            )
            disable_shadow(conn)
            rgb, _ = parse_color(item["stroke"], bg=bg)
            op = item.get("strokeOpacity", 1.0)
            blended = blend_rgba(rgb[0], rgb[1], rgb[2], op, bg=(239, 232, 218))
            conn.line.color.rgb = blended
            conn.line.width = Pt(max(1.0, item["strokeWidth"] * 0.5))
            if item.get("dashArray"):
                conn.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        elif kind == "rect":
            x, y, w, h = item["x"], item["y"], item["w"], item["h"]
            rx = item.get("rx", 10.0)
            sp = pptx_slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                px_to_pt(x),
                px_to_pt(y),
                px_to_pt(w),
                px_to_pt(h),
            )
            disable_shadow(sp)
            if len(sp.adjustments) > 0:
                sp.adjustments[0] = min(0.5, max(0.05, rx / max(1.0, min(w, h))))
            f_rgb, _ = parse_color(item.get("fill", "#FFFDF9"), bg=(239, 232, 218))
            sp.fill.solid()
            sp.fill.fore_color.rgb = f_rgb
            s_rgb, s_a = parse_color(item.get("stroke", "none"), bg=(239, 232, 218))
            if s_a > 0.01:
                sp.line.color.rgb = s_rgb
                sp.line.width = Pt(max(1.0, item.get("strokeWidth", 1.5) * 0.5))
                if item.get("dashArray"):
                    sp.line.dash_style = MSO_LINE_DASH_STYLE.DASH
            else:
                sp.line.fill.background()
        elif kind == "text":
            rot = item.get("rotation", 0)
            x, y, w, h = item["x"], item["y"], item["w"], item["h"]
            if rot in (-90, 90):
                cx = x + w / 2.0
                cy = y + h / 2.0
                unrot_w = h + 40.0
                unrot_h = w + 12.0
                bx = cx - unrot_w / 2.0
                by = cy - unrot_h / 2.0
                tx = pptx_slide.shapes.add_textbox(
                    px_to_pt(bx), px_to_pt(by), px_to_pt(unrot_w), px_to_pt(unrot_h)
                )
                tx.rotation = rot
            else:
                pad = 36.0
                tx = pptx_slide.shapes.add_textbox(
                    px_to_pt(x - pad / 2.0),
                    px_to_pt(y - 2.0),
                    px_to_pt(w + pad),
                    px_to_pt(h + 6.0),
                )
            disable_shadow(tx)
            tf = tx.text_frame
            tf.word_wrap = False
            tf.margin_left = Pt(0)
            tf.margin_right = Pt(0)
            tf.margin_top = Pt(0)
            tf.margin_bottom = Pt(0)
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            run = p.add_run()
            run.text = item["text"]
            style_run_font(
                run,
                item.get("fontFamily", "Inter"),
                item.get("fontSize", 14),
                item.get("fontWeight", 600),
                "normal",
                item.get("fill", "#161412"),
                0.8 if clean_font_family(item.get("fontFamily", "Inter")) == "Inter" else 0.0,
                bg=bg,
            )


def embed_fonts_in_pptx(pptx_path: Path, fonts_dir: Path | None):
    """Embed Cormorant Garamond and Inter TrueType fonts directly into the PPTX package."""
    if not fonts_dir or not fonts_dir.exists():
        return

    font_files = [
        ("font1.fntdata", "CormorantGaramond-Regular.ttf"),
        ("font2.fntdata", "CormorantGaramond-Bold.ttf"),
        ("font3.fntdata", "CormorantGaramond-Italic.ttf"),
        ("font4.fntdata", "CormorantGaramond-SemiBoldItalic.ttf"),
        ("font5.fntdata", "CormorantGaramond-SemiBold.ttf"),
        ("font6.fntdata", "CormorantGaramond-Medium.ttf"),
        ("font7.fntdata", "Inter-Regular.ttf"),
        ("font8.fntdata", "Inter-Bold.ttf"),
        ("font9.fntdata", "Inter-SemiBold.ttf"),
        ("font10.fntdata", "Inter-Medium.ttf"),
    ]
    for _, ttf_name in font_files:
        if not (fonts_dir / ttf_name).exists():
            return

    embedded_lst_xml = (
        "<p:embeddedFontLst>"
        '<p:embeddedFont><p:font typeface="Cormorant Garamond" pitchFamily="18" charset="0"/>'
        '<p:regular r:id="rIdFont1"/><p:bold r:id="rIdFont2"/><p:italic r:id="rIdFont3"/><p:boldItalic r:id="rIdFont4"/></p:embeddedFont>'
        '<p:embeddedFont><p:font typeface="Cormorant Garamond SemiBold" pitchFamily="18" charset="0"/>'
        '<p:regular r:id="rIdFont5"/><p:bold r:id="rIdFont2"/><p:italic r:id="rIdFont4"/><p:boldItalic r:id="rIdFont4"/></p:embeddedFont>'
        '<p:embeddedFont><p:font typeface="Cormorant Garamond Medium" pitchFamily="18" charset="0"/>'
        '<p:regular r:id="rIdFont6"/><p:bold r:id="rIdFont5"/></p:embeddedFont>'
        '<p:embeddedFont><p:font typeface="Inter" pitchFamily="34" charset="0"/>'
        '<p:regular r:id="rIdFont7"/><p:bold r:id="rIdFont8"/></p:embeddedFont>'
        '<p:embeddedFont><p:font typeface="Inter SemiBold" pitchFamily="34" charset="0"/>'
        '<p:regular r:id="rIdFont9"/><p:bold r:id="rIdFont8"/></p:embeddedFont>'
        '<p:embeddedFont><p:font typeface="Inter Medium" pitchFamily="34" charset="0"/>'
        '<p:regular r:id="rIdFont10"/><p:bold r:id="rIdFont9"/></p:embeddedFont>'
        "</p:embeddedFontLst>"
    )

    tmp_path = pptx_path.with_suffix(".tmp.pptx")
    with zipfile.ZipFile(pptx_path, "r") as zin, zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename.startswith("ppt/fonts/"):
                continue
            raw = zin.read(item.filename)
            if item.filename == "[Content_Types].xml":
                txt = raw.decode("utf-8")
                if 'Extension="fntdata"' not in txt:
                    txt = txt.replace(
                        "</Types>",
                        '<Default Extension="fntdata" ContentType="application/x-fontdata"/></Types>',
                    )
                raw = txt.encode("utf-8")
            elif item.filename == "ppt/_rels/presentation.xml.rels":
                txt = raw.decode("utf-8")
                if "rIdFont1" not in txt:
                    rels = "".join(
                        f'<Relationship Id="rIdFont{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font" Target="fonts/font{i}.fntdata"/>'
                        for i in range(1, len(font_files) + 1)
                    )
                    txt = txt.replace("</Relationships>", rels + "</Relationships>")
                raw = txt.encode("utf-8")
            elif item.filename == "ppt/presentation.xml":
                txt = raw.decode("utf-8")
                txt = re.sub(r"<p:embeddedFontLst>.*?</p:embeddedFontLst>", "", txt)
                txt = txt.replace('type="screen4x3"', "")
                if 'embedTrueTypeFonts="1"' not in txt:
                    txt = txt.replace(
                        "<p:presentation ",
                        '<p:presentation embedTrueTypeFonts="1" ',
                    )
                txt = txt.replace(
                    "<p:defaultTextStyle>",
                    embedded_lst_xml + "<p:defaultTextStyle>",
                )
                raw = txt.encode("utf-8")
            zout.writestr(item, raw)

        for fnt_name, ttf_name in font_files:
            zout.writestr(f"ppt/fonts/{fnt_name}", (fonts_dir / ttf_name).read_bytes())

    tmp_path.replace(pptx_path)


def diff_pptx_texts(old_path: Path, new_path: Path):
    """Print slide-by-slide text differences between two PPTX files."""
    prs_old = Presentation(str(old_path))
    prs_new = Presentation(str(new_path))
    max_slides = max(len(prs_old.slides), len(prs_new.slides))
    for i in range(max_slides):
        old_texts = []
        new_texts = []
        if i < len(prs_old.slides):
            for sh in prs_old.slides[i].shapes:
                if sh.has_text_frame and sh.text_frame.text.strip():
                    old_texts.append(sh.text_frame.text.strip())
        if i < len(prs_new.slides):
            for sh in prs_new.slides[i].shapes:
                if sh.has_text_frame and sh.text_frame.text.strip():
                    new_texts.append(sh.text_frame.text.strip())
        if old_texts != new_texts:
            print(f"=== SLIDE {i + 1} DIFF ===")
            print("OLD:", old_texts)
            print("NEW:", new_texts)


def build_editable_pptx(html_path: Path, pptx_out: Path, fonts_dir: Path | None, slide_bg_rgb=DEFAULT_SLIDE_BG_RGB):
    from playwright.sync_api import sync_playwright

    prs = Presentation()
    prs.slide_width = Inches(13.333333)  # 960 pt
    prs.slide_height = Inches(7.5)       # 540 pt
    blank_layout = prs.slide_layouts[6]

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome-stable",
            headless=True,
            args=["--no-sandbox", "--disable-gpu"],
        )
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=2,
        )
        page = context.new_page()
        page.goto(f"file://{html_path.resolve()}", wait_until="networkidle")
        page.wait_for_timeout(1200)

        page.evaluate("""
            () => {
                const ctrl = document.querySelector('.deck-Controls');
                const prog = document.querySelector('.progress-track');
                const drawer = document.querySelector('.notes-drawer');
                if (ctrl) ctrl.style.display = 'none';
                if (prog) prog.style.display = 'none';
                if (drawer) drawer.style.display = 'none';
            }
        """)

        total_slides = page.evaluate(
            "() => (window.SLIDES_DATA || window.SLIDES || document.querySelectorAll('.slide')).length"
        )
        slides_meta = page.evaluate(
            "() => (window.SLIDES_DATA || window.SLIDES || []).map(s => ({ id: s.id, title: s.title, chapter: s.chapter, notes: s.notes }))"
        )

        for idx in range(total_slides):
            page.evaluate(
                f"""
                () => {{
                    const slides = document.querySelectorAll('.slide');
                    slides.forEach((s, i) => {{
                        s.style.transition = 'none';
                        if (i === {idx}) s.classList.add('active');
                        else s.classList.remove('active');
                    }});
                }}
                """
            )
            page.wait_for_timeout(120)

            data = page.evaluate(JS_EXTRACT_SLIDE)
            pptx_slide = prs.slides.add_slide(blank_layout)

            bg = pptx_slide.background
            bg.fill.solid()
            bg.fill.fore_color.rgb = RGBColor(*slide_bg_rgb)

            if data["artFrames"]:
                page.evaluate("""
                    () => {
                        const s = document.querySelector('.slide.active');
                        if (!s) return;
                        s.querySelectorAll('.art-caption, .brain-toggle-btn, #brainSvgOverlay g').forEach(el => {
                            el.dataset.prevVis = el.style.visibility || '';
                            el.style.visibility = 'hidden';
                        });
                    }
                """)
                art_locators = page.locator(".slide.active .art-frame")
                for af_idx, af in enumerate(data["artFrames"]):
                    png_bytes = art_locators.nth(af_idx).screenshot(type="png")
                    pptx_slide.shapes.add_picture(
                        io.BytesIO(png_bytes),
                        px_to_pt(af["x"]),
                        px_to_pt(af["y"]),
                        width=px_to_pt(af["w"]),
                        height=px_to_pt(af["h"]),
                    )
                page.evaluate("""
                    () => {
                        const s = document.querySelector('.slide.active');
                        if (!s) return;
                        s.querySelectorAll('.art-caption, .brain-toggle-btn, #brainSvgOverlay g').forEach(el => {
                            el.style.visibility = el.dataset.prevVis || '';
                        });
                    }
                """)

            for sh in data["shapes"]:
                add_box_shape(pptx_slide, sh, bg=slide_bg_rgb)

            if data["svgItems"]:
                add_svg_items(pptx_slide, data["svgItems"], bg=slide_bg_rgb)

            for tb in data["texts"]:
                add_text_box(pptx_slide, tb, bg=slide_bg_rgb)

            if idx < len(slides_meta):
                meta = slides_meta[idx]
                notes_slide = pptx_slide.notes_slide
                tf = notes_slide.notes_text_frame
                tf.text = f"Слайд {meta.get('id', idx + 1)}: {meta.get('title', '')}\nРаздел: {meta.get('chapter', '')}\n\n{meta.get('notes', '')}"

        browser.close()

    prs.save(str(pptx_out))
    embed_fonts_in_pptx(pptx_out, fonts_dir)
    size_mb = pptx_out.stat().st_size / (1024 * 1024)
    print(f"Saved 100% native editable PPTX: {pptx_out} ({size_mb:.2f} MB)")


def main():
    parser = argparse.ArgumentParser(description="Export HTML/CSS/JS slides to native editable PPTX or diff two PPTX files.")
    parser.add_argument("--html", type=Path, help="Path to index.html of the presentation")
    parser.add_argument("--out", type=Path, help="Output .pptx path")
    parser.add_argument("--fonts-dir", type=Path, default=None, help="Optional directory containing static .ttf font files to embed")
    parser.add_argument("--diff-old", type=Path, default=None, help="Baseline .pptx file for text diffing")
    parser.add_argument("--diff-new", type=Path, default=None, help="Edited .pptx file for text diffing")
    args = parser.parse_args()

    if args.diff_old and args.diff_new:
        diff_pptx_texts(args.diff_old, args.diff_new)
        return

    if not args.html or not args.out:
        parser.error("Provide --html and --out (or --diff-old and --diff-new).")

    fonts_dir = args.fonts_dir
    if fonts_dir is None and (args.html.parent / "fonts").exists():
        fonts_dir = args.html.parent / "fonts"

    build_editable_pptx(args.html, args.out, fonts_dir)


if __name__ == "__main__":
    main()
