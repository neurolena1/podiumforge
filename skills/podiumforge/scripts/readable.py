#!/usr/bin/env python3
"""Carousel readability, independent of markup. One line per slide (ok or issues).
Checks ALL visible text (HTML and SVG): size, contrast from real pixels (text is hidden and the background captured),
clashing colors (saturated complementary colors with low contrast), an empty band at the bottom.
Usage: python3 readable.py out   (accept.py runs it itself)"""
import asyncio, colorsys, io, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
from PIL import Image
d = Path(sys.argv[1])
JS = r"""
() => {
  const out = [];
  document.querySelectorAll('.slide').forEach(s => {
    const sr = s.getBoundingClientRect(), items = [], boxes = [];
    const tw = document.createTreeWalker(s, NodeFilter.SHOW_TEXT); let n;
    while (n = tw.nextNode()) {
      const t = n.textContent.replace(/\s+/g, ' ').trim(); if (!t) continue;
      const el = n.parentElement; if (!el || el.closest('style,script,title,defs')) continue;
      const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) continue;
      const rg = document.createRange(); rg.selectNodeContents(n);
      const rects = [...rg.getClientRects()].filter(q => q.width > 1 && q.height > 1); if (!rects.length) continue;
      const svg = el instanceof SVGElement; let fs = parseFloat(cs.fontSize);
      if (svg) { const m = el.getScreenCTM(); if (m) fs *= Math.hypot(m.a, m.b); }
      else { let sc = 1; for (let e = el; e && e !== s; e = e.parentElement) { const tr = getComputedStyle(e).transform;
        if (tr && tr !== 'none') { const mm = tr.match(/matrix\(([^)]+)\)/); if (mm) { const a = mm[1].split(',').map(Number); sc *= Math.hypot(a[0], a[1]); } } } fs *= sc; }
      let op = 1, rot = false; for (let e = el; e && e !== s; e = e.parentElement) { op *= parseFloat(getComputedStyle(e).opacity); const tr = getComputedStyle(e).transform; if (tr && tr !== 'none') { const mm = tr.match(/matrix\(([^)]+)\)/); if (mm && Math.abs(+mm[1].split(',')[1]) > .02) rot = true; } }
      items.push({t, fs, cap: svg || !!el.closest('.lbl,.cap,figcaption,.chip,th'), col: svg ? cs.fill : cs.color, op, rot, fw: parseInt(cs.fontWeight) || 400,
        rects: rects.map(q => [q.left - sr.left, q.top - sr.top, q.right - sr.left, q.bottom - sr.top])});
    }
    s.querySelectorAll('img,svg,canvas,video,*').forEach(e => {
      if (e === s || e.closest('.nick,.pat,.bgpat') || (e.closest('svg') && e.tagName !== 'svg')) return;
      { const q0 = e.getBoundingClientRect(); const edges = (Math.abs(q0.left-sr.left)<2)+(Math.abs(q0.right-sr.right)<2)+(Math.abs(q0.top-sr.top)<2)+(Math.abs(q0.bottom-sr.bottom)<2); if (edges >= 2 && !e.innerText.trim()) return; }
      const q = e.getBoundingClientRect(); if (q.width < 20 || q.height < 20) return;
      const cs = getComputedStyle(e), bg = cs.backgroundColor.match(/rgba?\(([^)]+)\)/); let a = 0;
      if (bg) { const p = bg[1].split(','); a = p.length > 3 ? +p[3] : 1; }
      const media = ['IMG','SVG','CANVAS','VIDEO'].includes(e.tagName.toUpperCase());
      if (media || (a > .5 && q.width * q.height < sr.width * sr.height * .6)) boxes.push([q.left - sr.left, q.top - sr.top, q.right - sr.left, q.bottom - sr.top]);
    });
    out.push({id: s.id, w: sr.width, h: sr.height, items, boxes});
  });
  return out;
}
"""
HIDE = ("*{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;"
        "-webkit-text-stroke:0!important;caret-color:transparent!important}"
        "svg text,svg tspan{fill:transparent!important;stroke:transparent!important}")
def parse(c):
    m = re.match(r'rgba?\(([^)]+)\)', c.strip())
    if not m: return (0, 0, 0, 1)
    a = [float(x) for x in m.group(1).replace('/', ',').split(',')[:4]]
    return (a[0], a[1], a[2], a[3] if len(a) > 3 else 1.0)
def lum(r, g, b):
    f = lambda v: (v / 255 / 12.92) if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)
def cr(l1, l2): return (max(l1, l2) + .05) / (min(l1, l2) + .05)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 2200, 'height': 1600})
        await pg.goto((d / 'deck.html').resolve().as_uri()); await pg.evaluate('document.fonts.ready')
        data = await pg.evaluate(JS)
        await pg.add_style_tag(content=HIDE); await pg.wait_for_timeout(150)
        els = await pg.query_selector_all('.slide'); shots = []
        for e in els: shots.append(Image.open(io.BytesIO(await e.screenshot())).convert('RGB'))
        await b.close(); return data, shots
data, shots = asyncio.run(main()); bad = 0
for s, im in zip(data['slides'] if isinstance(data, dict) else data, shots):
    W, H = s['w'], s['h']; MIN = 40 if W >= 1500 else 34; iss = []
    for it in s['items']:
        t = it['t']; short = t[:14]; nick = bool(re.fullmatch(r'@\w+', t)); src = t.lower().startswith(('источник', 'source'))
        need = 24 if nick else (30 if src else (28 if ('--deck' in sys.argv and it.get('cap')) else MIN))
        if it['fs'] < need - .5: iss.append(f"too small {it['fs']:.0f}px<{need} {short!r}")
        cr_, cg_, cb_, ca = parse(it['col']); ca *= it['op']; worst = 99; hsv_bg = None; ls = []; busy = False
        for x0, y0, x1, y1 in it["rects"]:
            if it['rot']:
                cx, cy, hw, hh = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * .2, (y1 - y0) * .2; x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
            box = (max(0, int(x0)), max(0, int(y0)), min(int(W), int(x1)), min(int(H), int(y1)))
            if box[2] - box[0] < 2 or box[3] - box[1] < 2: continue
            crop = im.crop(box); px = list(crop.resize((min(40, box[2] - box[0]), min(12, box[3] - box[1]))).getdata())
            gq = crop.convert('L').point(lambda v: 255 if v < 90 else 0); dark = sum(gq.histogram()[255:]) / max(1, gq.width * gq.height); busy = busy or (.008 < dark < .5 and lum(*sorted(px, key=lambda q: lum(*q))[len(px) // 2]) > .3)
            for (r, g, b) in px:
                rr, gg, bb = (ca * cr_ + (1 - ca) * r, ca * cg_ + (1 - ca) * g, ca * cb_ + (1 - ca) * b)
                ls.append(cr(lum(rr, gg, bb), lum(r, g, b)))
            mid = sorted(px, key=lambda q: lum(*q))[len(px) // 2]; hsv_bg = hsv_bg or colorsys.rgb_to_hsv(*(v / 255 for v in mid))
        if not ls: continue
        if busy: iss.append(f"text on a busy background (pattern, lines) {short!r}: put a plate under it")
        ls.sort(); c10 = ls[int(len(ls) * .1)]; big = it['fs'] >= 48 or (it['fs'] >= 38 and it['fw'] >= 700)
        if c10 < (3 if big else 4.5): iss.append(f"contrast {c10:.1f} {short!r}")
        if hsv_bg:
            ht, st, vt = colorsys.rgb_to_hsv(cr_ / 255, cg_ / 255, cb_ / 255); hb, sb, vb = hsv_bg; dh = abs(ht - hb) * 360; dh = min(dh, 360 - dh)
            if st > .5 and sb > .5 and vt > .45 and vb > .45 and 100 <= dh <= 260 and c10 < 5.5 and it['fs'] < 60: iss.append(f"colors clash {short!r}")
    nicks = [it for it in s['items'] if re.fullmatch(r'@\w+', it['t'])]
    low = max([r[3] for it in s['items'] if not re.fullmatch(r'@\w+', it['t']) for r in it['rects']] + [b[3] for b in s['boxes']] or [0])
    top_n = min([r[1] for it in nicks for r in it['rects']] or [H - 90])
    if top_n - low > H * (.2 if '--deck' in sys.argv else .12): iss.append(f"empty band at the bottom {top_n - low:.0f}px, content is bunched at the top")
    seen = []; iss = [i for i in iss if not (i in seen or seen.append(i))]
    bad += bool(iss)
    if iss or '--quiet' not in sys.argv: print(s['id'], 'readability:', '; '.join(iss[:6]) + (f' (+{len(iss)-6})' if len(iss) > 6 else '') or 'ok')
print('READABILITY:', 'issues found' if bad else 'ok')
sys.exit(1 if bad else 0)
