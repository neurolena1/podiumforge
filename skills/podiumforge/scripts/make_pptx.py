#!/usr/bin/env python3
"""deck.html -> deck.pptx (16:9) + notes.md.
Default: every slide is a picture of everything except text (background, shapes, illustrations), and the text is put on top
as real PowerPoint text boxes at the same places, so it can be edited in PowerPoint. Speaker notes go to the notes pane.
--flat: each slide is one picture (looks exactly like the PNG, text not editable).
Fonts: PowerPoint uses the fonts installed on the viewer's computer; the script prints which fonts to install
(free Google Fonts) so the editable text looks as designed.
Usage: python3 make_pptx.py out [--flat]"""
import asyncio, io, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
d = Path(sys.argv[1]); FLAT = '--flat' in sys.argv
EMU = 6350  # 1 px of a 1920x1080 slide = 1/144 inch on a 13.333 x 7.5 inch PowerPoint slide
HIDE = "#__hide__ * { color: transparent !important; -webkit-text-fill-color: transparent !important; text-shadow: none !important; caret-color: transparent !important; }"
JS = r"""(i) => {
  const s = document.querySelectorAll('.slide')[i], sr = s.getBoundingClientRect();
  const isBlock = e => !/^inline/.test(getComputedStyle(e).display) || e === s;
  const blockOf = n => { let e = n.parentElement; while (e && !isBlock(e)) e = e.parentElement; return e; };
  const groups = new Map(), w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT); let n;
  while (n = w.nextNode()) {
    if (n.nodeType === 1) { if (n.tagName === 'BR') { const b = blockOf(n); if (groups.has(b)) groups.get(b).runs.push({br: true}); } continue; }
    const t = n.textContent; if (!t.trim()) { const b = blockOf(n); if (groups.has(b) && t.length) groups.get(b).runs.push({t: ' ', st: groups.get(b).runs.at(-1)?.st}); continue; }
    const pe = n.parentElement; if (pe.closest('aside.notes, style, script, title, svg')) continue;
    const cs = getComputedStyle(pe); if (cs.visibility === 'hidden' || cs.display === 'none') continue;
    const b = blockOf(n), r = document.createRange(); r.selectNodeContents(n); const q = r.getBoundingClientRect(); if (!q.width) continue;
    if (!groups.has(b)) groups.set(b, {runs: [], box: null, cs: getComputedStyle(b)});
    const g = groups.get(b); g.box = g.box ? {l: Math.min(g.box.l, q.left), t: Math.min(g.box.t, q.top), r: Math.max(g.box.r, q.right), b: Math.max(g.box.b, q.bottom)} : {l: q.left, t: q.top, r: q.right, b: q.bottom};
    let text = t.replace(/\s+/g, ' '); if (cs.textTransform === 'uppercase') text = text.toUpperCase();
    g.runs.push({t: text, st: {c: cs.color, fs: parseFloat(cs.fontSize), fw: parseInt(cs.fontWeight) || 400, it: cs.fontStyle === 'italic', ff: cs.fontFamily.split(',')[0].replace(/["']/g, '').trim(), ls: parseFloat(cs.letterSpacing) || 0}});
  }
  const out = [];
  groups.forEach((g, b) => { if (!g.box) return; const al = g.cs.textAlign;
    out.push({x: g.box.l - sr.left, y: g.box.t - sr.top, w: g.box.r - g.box.l, h: g.box.b - g.box.t, align: al === 'center' ? 'c' : (al === 'right' || al === 'end') ? 'r' : 'l',
      lh: parseFloat(g.cs.lineHeight) || 0, runs: g.runs}); });
  const notes = s.querySelector('aside.notes'); return {boxes: out, notes: notes ? notes.innerText.trim() : '', title: (s.querySelector('h1,h2') || {}).innerText || ''};
}"""
def rgb(c):
    m = re.findall(r'[\d.]+', c); return RGBColor(int(float(m[0])), int(float(m[1])), int(float(m[2])))
async def main():
    prs = Presentation(); prs.slide_width, prs.slide_height = Emu(1920 * EMU), Emu(1080 * EMU); blank = prs.slide_layouts[6]
    fonts, md = set(), ['# Speaker notes', '']
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 2200, 'height': 1600})
        await pg.goto((d / 'deck.html').resolve().as_uri()); await pg.evaluate('document.fonts.ready')
        await pg.add_style_tag(content='aside.notes, .present-ui { display: none !important; }')
        els = await pg.query_selector_all('.slide'); print('slides:', len(els))
        for i, el in enumerate(els):
            info = await pg.evaluate(JS, i)
            if not FLAT: await pg.evaluate("document.body.id = '__hide__'"); await pg.add_style_tag(content=HIDE) if i == 0 else None
            png = await el.screenshot()
            if not FLAT: await pg.evaluate("document.body.id = ''")
            sl = prs.slides.add_slide(blank)
            sl.shapes.add_picture(io.BytesIO(png), 0, 0, prs.slide_width, prs.slide_height)
            if not FLAT:
                for bx in info['boxes']:
                    pad = 6; tb = sl.shapes.add_textbox(Emu(int((bx['x'] - pad) * EMU)), Emu(int((bx['y'] - 2) * EMU)), Emu(int((bx['w'] + 2 * pad) * EMU * 1.04)), Emu(int((bx['h'] + 4) * EMU)))
                    fs0 = max((r['st']['fs'] for r in bx['runs'] if r.get('st')), default=40); one_line = bx['h'] < fs0 * 1.7 and not any(r.get('br') for r in bx['runs'])
                    tf = tb.text_frame; tf.word_wrap = not one_line; tf.auto_size = None; tf.vertical_anchor = MSO_ANCHOR.TOP  # one-line text never wraps, even with a wider substitute font
                    for side in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'): setattr(tf, side, Emu(int((pad if 'left' in side or 'right' in side else 0) * EMU)))
                    para = tf.paragraphs[0]; para.alignment = {'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}.get(bx['align'], PP_ALIGN.LEFT)
                    first = next((r['st'] for r in bx['runs'] if r.get('st')), None)
                    if bx['lh'] and first: para.line_spacing = Pt(bx['lh'] * .5)
                    runs = bx['runs']
                    while runs and runs[0].get('t', '').strip() == '': runs = runs[1:]
                    for k, r in enumerate(runs):
                        if r.get('br'): para = tf.add_paragraph(); para.alignment = tf.paragraphs[0].alignment; para.line_spacing = tf.paragraphs[0].line_spacing; continue
                        st = r.get('st') or first; t = r['t'] if k else r['t'].lstrip()
                        if k == len(runs) - 1: t = t.rstrip()
                        if not t or not st: continue
                        ru = para.add_run(); ru.text = t; f = ru.font
                        f.size = Pt(st['fs'] * .5); f.bold = st['fw'] >= 600; f.italic = st['it']; f.name = st['ff']; f.color.rgb = rgb(st['c']); fonts.add(st['ff'])
            if info['notes']: sl.notes_slide.notes_text_frame.text = info['notes']
            md += [f"## {i + 1}. {info['title'].strip()}", '', info['notes'] or '(no notes)', '']
        await b.close()
    if (d / 'sources.md').exists(): md += ['', (d / 'sources.md').read_text(encoding='utf-8').strip(), '']
    prs.save(d / 'deck.pptx'); (d / 'notes.md').write_text('\n'.join(md), encoding='utf-8')
    print('pptx ok:', 'flat pictures' if FLAT else 'editable text boxes over slide pictures', '| notes.md written')
    if fonts: print('fonts used (install them for editing in PowerPoint, free at fonts.google.com):', ', '.join(sorted(fonts)))
asyncio.run(main())
