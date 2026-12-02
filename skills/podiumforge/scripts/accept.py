#!/usr/bin/env python3
"""Acceptance check of a finished 16:9 deck (deck.html). Prints ONE line per slide (ok or a list of issues) + contact.png.
Usage: python3 accept.py out [--card card.json] [--nick @handle]
Checks per slide: heading <=8 words, visible text <=40 words, body text >=40 px, at most 4 font sizes, lines <=60 characters,
at most 7 elements, 5% safe margins, overlaps, overflow, contrast, clipped or tiny SVG pictures, speaker notes present,
the same layout not 3 times in a row, empty space and density from pixels; fonts embedded; one heading look; one picture type.
Assumes: <section class="slide" data-layout="..."> with h1/h2 headings, p/li text, <aside class="notes"> per slide."""
import asyncio, json, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
from PIL import Image
args = sys.argv[1:]
d = Path(args[0]); card = None; nick = None
CARD = json.loads(Path(args[args.index('--card') + 1]).read_text()) if '--card' in args else {}
if CARD:
    card = CARD.get('colors')
    if isinstance(card, dict): card = list(card.values())  # tolerate {"bg": "#hex"}: the card format is a plain list
    card = [h for h in (card or []) if isinstance(h, str) and re.fullmatch(r'#[0-9A-Fa-f]{6}', h)]
if '--nick' in args: nick = args[args.index('--nick') + 1]
JS = r"""
() => {
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); const a = m[1].split(',').map(Number); return {r:a[0], g:a[1], b:a[2], a: a.length > 3 ? a[3] : 1}; };
  const lum = c => { const f = v => { v/=255; return v <= .03928 ? v/12.92 : Math.pow((v+.055)/1.055, 2.4); }; return .2126*f(c.r)+.7152*f(c.g)+.0722*f(c.b); };
  const bgOf = el => { for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c.a > .9) return c; } return {r:255,g:255,b:255,a:1}; };
  const out = [];
  document.querySelectorAll('.slide').forEach(s => {
    const sr = s.getBoundingClientRect();
    const items = [...s.querySelectorAll('h1, h2, h3, p, li, td, th, .nick, .src, .chip, .acc, .lbl')].filter(el => !el.closest('aside.notes') && !el.querySelector('p,li') && el.getClientRects().length).map(el => {
      const r = el.getBoundingClientRect(), cs = getComputedStyle(el), bx = el.closest('.box');
      let inset = null; if (bx) { const b = bx.getBoundingClientRect(); inset = Math.min(r.left-b.left, b.right-r.right, r.top-b.top, b.bottom-r.bottom); }
      const l1 = lum(parse(cs.color)), l2 = lum(bgOf(el));
      return {el, fw: parseInt(getComputedStyle(el).fontWeight) || 400, tag: el.tagName, cls: el.className, prompt: !!el.closest('.prompt'), text: el.innerText.replace(/\s+/g,' ').trim(), x: r.left-sr.left, y: r.top-sr.top, r: r.right-sr.left, b: r.bottom-sr.top,
        inset, fs: parseFloat(cs.fontSize), cr: (Math.max(l1,l2)+.05)/(Math.min(l1,l2)+.05),
        over: el.scrollHeight > el.clientHeight + parseFloat(cs.fontSize)*0.25};
    });
    const pairs = [];
    for (let i = 0; i < items.length; i++) for (let j = i+1; j < items.length; j++) {
      const A = items[i], B = items[j]; if (A.el.contains(B.el) || B.el.contains(A.el)) continue;
      if (A.x < B.r && B.x < A.r && A.y < B.b && B.y < A.b) pairs.push(A.text.slice(0,16)+' x '+B.text.slice(0,16));
    }
    const tx = [...s.querySelectorAll('h1, h2, h3, p, li, .nick, .src, .box, .cta')].filter(e => !e.closest('aside.notes')).map(e => ({e, r: e.getBoundingClientRect()}));
    s.querySelectorAll('.stk, .deco').forEach(d => {
      const q = d.getBoundingClientRect(), m = q.width * .12;
      const a = {l: q.left+m, r: q.right-m, t: q.top+m, b: q.bottom-m};
      tx.forEach(({e, r}) => { if (e.contains(d) || d.contains(e)) return;
        if (a.l < r.right && r.left < a.r && a.t < r.bottom && r.top < a.b) pairs.push('decoration x ' + (e.innerText||'').replace(/\s+/g,' ').trim().slice(0,16)); });
    });
    const blocks = [...s.querySelectorAll('.box, .frame, img, svg')].filter(e => !e.closest('.stk,.deco') && !e.matches('.stk,.deco') && !(e.tagName.toLowerCase()==='svg' && e.parentElement.closest('svg')) && !(e.tagName.toLowerCase()==='svg' && e.closest('.frame,.box')) && !(e.tagName.toLowerCase()==='img' && e.closest('.frame,.box')));
    const nm = e => (e.innerText||'').replace(/\s+/g,' ').trim().slice(0,16) || e.tagName.toLowerCase();
    for (let i = 0; i < blocks.length; i++) { const q = blocks[i].getBoundingClientRect();
      tx.forEach(({e, r}) => { if (e.contains(blocks[i]) || blocks[i].contains(e) || e.matches('.box,.cta')) return;
        if (q.left < r.right - 2 && r.left < q.right - 2 && q.top < r.bottom - 2 && r.top < q.bottom - 2) pairs.push('block ' + nm(blocks[i]) + ' x ' + nm(e)); });
      for (let j = i+1; j < blocks.length; j++) { if (blocks[i].contains(blocks[j]) || blocks[j].contains(blocks[i])) continue; const w = blocks[j].getBoundingClientRect();
        if (q.left < w.right - 2 && w.left < q.right - 2 && q.top < w.bottom - 2 && w.top < q.bottom - 2) pairs.push('block ' + nm(blocks[i]) + ' x block ' + nm(blocks[j])); }
    }
    const h2 = s.querySelector('h2') || s.querySelector('h1'); let head = null;
    let hpos = null; if (h2) { const hr = h2.getBoundingClientRect(); hpos = [Math.round(hr.left - sr.left), Math.round(hr.top - sr.top)]; const c = getComputedStyle(h2); head = [c.textTransform, c.textAlign === 'start' ? 'left' : c.textAlign, c.fontFamily.split(',')[0]].join('/'); }
    let raster = 0, vector = 0; const A = sr.width * sr.height;
    s.querySelectorAll('img, svg').forEach(e => { if (e.closest('.stk,.deco') || (e.tagName.toLowerCase()==='svg' && e.parentElement.closest('svg'))) return;
      const q = e.getBoundingClientRect(), a = q.width * q.height / A; if (a < .08) return;
      if (e.tagName.toLowerCase() === 'img') raster += 1; else vector += e.querySelector('image') ? 0 : 1, raster += e.querySelector('image') ? 1 : 0; });
    s.querySelectorAll('*').forEach(e => { const bi = getComputedStyle(e).backgroundImage; if (bi && /data:image\/(png|jpe?g|webp)|url\(.*\.(png|jpe?g|webp)/i.test(bi)) { const q = e.getBoundingClientRect(); if (q.width*q.height/A > .08) raster += 1; } });
    s.querySelectorAll('svg[viewBox]').forEach(sv => { if (sv.closest('.stk,.deco') || sv.parentElement.closest('svg')) return;
      const vb = sv.viewBox.baseVal, q = sv.getBoundingClientRect(); if (!vb || !vb.width) return;
      const par = (sv.getAttribute('preserveAspectRatio') || '').includes('slice'), k = par ? Math.max(q.width/vb.width, q.height/vb.height) : Math.min(q.width/vb.width, q.height/vb.height);
      const W2 = vb.width*k, H2 = vb.height*k, L = q.left + (q.width-W2)/2, T = q.top + (q.height-H2)/2;
      const box = {l: Math.max(L, q.left), t: Math.max(T, q.top), r: Math.min(L+W2, q.right), b: Math.min(T+H2, q.bottom)};
      let cut = 0; sv.querySelectorAll('path,circle,ellipse,rect,polygon,line,g>*').forEach(e => { if (e.tagName==='g') return; const r = e.getBoundingClientRect(); if (r.width*r.height > W2*H2*.5) return;
        if (r.left < box.l-4 || r.top < box.t-4 || r.right > box.r+4 || r.bottom > box.b+4) cut++; });
      if (cut) pairs.push('picture clipped at its edge: ' + cut + ' elements');
      });
    { const fl = [...s.children].filter(e => !e.matches('.pat,.nick,.stk,.deco,aside.notes') && e.getClientRects().length && getComputedStyle(e).position !== 'absolute' && !(e.children.length === 0 && !e.innerText.trim() && getComputedStyle(e).backgroundColor.match(/rgba\(0, 0, 0, 0\)|transparent/))).map(e => e.getBoundingClientRect()).sort((a, b) => a.top - b.top);
      for (let i = 1; i < fl.length; i++) { const g = fl[i].top - fl[i-1].bottom; if (g > sr.height * .25) pairs.push('gap between blocks ' + Math.round(g) + ' px'); } }
    { const M = 96, MBb = 54;
      s.querySelectorAll('.card,.box,.prompt,.art,.frame,.cta,.chip,img,svg').forEach(e => {
        if (e.closest('.stk,.deco,.pat,.bgpat,.nick') || (e.tagName.toLowerCase() === 'svg' && e.parentElement.closest('svg,.art,.frame,.icon,.box,.card')) || (e.tagName.toLowerCase() === 'img' && e.closest('.art,.frame,.box,.card'))) return;
        const r = e.getBoundingClientRect(), x0 = r.left - sr.left, x1 = sr.right - r.right, y0 = r.top - sr.top, y1 = sr.bottom - r.bottom;
        if ([x0, x1, y0, y1].filter(v => v < 2).length >= 2 && !(e.innerText || '').trim()) return;  // full-bleed background
        if (x0 < M - 1 || x1 < M - 1 || y0 < 54 - 1 || y1 < MBb - 1) pairs.push('block near the edge (margin <' + M + ' px): ' + ((e.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 16) || e.tagName.toLowerCase()));
      }); }
    { const tails = []; s.querySelectorAll('.card,.box').forEach(c => {  // a plate stretched taller than its content: an empty tail inside it
        if (c.closest('.stk,.deco,.pat,.bgpat,.nick,aside.notes') || !c.getClientRects().length) return;
        const q = c.getBoundingClientRect(); if (q.height < 260) return;
        let low = -1e9; const tw2 = document.createTreeWalker(c, NodeFilter.SHOW_TEXT); let t2;
        while (t2 = tw2.nextNode()) { if (!t2.textContent.trim() || t2.parentElement.closest('aside.notes')) continue; const rg = document.createRange(); rg.selectNodeContents(t2); const b = rg.getBoundingClientRect().bottom; if (b > low) low = b; }
        c.querySelectorAll('img,svg').forEach(p => { if (p.parentElement.closest('svg')) return; const b = p.getBoundingClientRect(); if (b.width && b.bottom > low) low = b.bottom; });
        if (low < -1e8) return;
        const tail = q.bottom - low; if (tail > Math.max(q.height * .3, 140)) tails.push([Math.round(q.height), Math.round(tail)]);
      });
      if (tails.length) { const w = tails.sort((a, b) => b[1] - a[1])[0]; pairs.push('empty plate: ' + tails.length + ' card(s) taller than their content (worst: ' + w[0] + ' px tall, ' + w[1] + ' px empty at the bottom): shrink the card to its content, enlarge the text, or put a picture, icon or big number inside'); } }
    const vis = items.filter(i => !/nick|src|foot/.test(i.cls));
    const sz = new Set(), tw = document.createTreeWalker(s, NodeFilter.SHOW_TEXT); let tn;
    while (tn = tw.nextNode()) { const pe = tn.parentElement; if (tn.textContent.trim() && !pe.closest('aside.notes,.nick,.src,.foot,style,script,svg') && pe.getClientRects().length) sz.add(Math.round(parseFloat(getComputedStyle(pe).fontSize) / 2) * 2); }
    const sizes = [...sz];
    const lines = vis.filter(i => /^(P|LI|TD)$/.test(i.tag)).map(i => { const lh = parseFloat(getComputedStyle(i.el).lineHeight) || i.fs * 1.3, n = Math.max(1, Math.round((i.b - i.y) / lh)); return [Math.round(i.text.length / n), i.text.slice(0, 16)]; }).filter(x => x[0] > 60);
    const kids = e => [...e.children].filter(c => c.getClientRects().length && !c.matches('aside.notes,.stk,.deco,.nick,.src,.foot,script,style') && getComputedStyle(c).position !== 'absolute');
    const count = e => { const k = kids(e), cs = getComputedStyle(e), flex = /flex|grid/.test(cs.display), row = cs.display.includes('grid') || !cs.flexDirection.startsWith('column');
      const own = parse(cs.backgroundColor).a > .3 || parseFloat(cs.borderTopWidth) > 1;
      if (k.length >= 2 && (e === s || (flex && row && !own) || (!own && /^(UL|OL)$/.test(e.tagName)) || (flex && !row && !own && !e.querySelector('h3,img,svg')))) return k.reduce((a, c) => a + count(c), 0);
      return 1; };
    const units = {length: count(s)};
    const drawn = e => { if (e.tagName.toLowerCase() !== 'svg') return e.getBoundingClientRect(); let l = 1e9, t = 1e9, r = -1e9, bb = -1e9;
      e.querySelectorAll('path,circle,ellipse,rect,polygon,polyline,line,image,text').forEach(c => { const q = c.getBoundingClientRect(); if (!q.width && !q.height) return; l = Math.min(l, q.left); t = Math.min(t, q.top); r = Math.max(r, q.right); bb = Math.max(bb, q.bottom); });
      return l < 1e9 ? {left: l, top: t, width: r - l, height: bb - t} : e.getBoundingClientRect(); };
    const pics = [...s.querySelectorAll('img, svg')].filter(e => !e.closest('.stk,.deco,.pat,.bgpat,.nick,aside.notes') && !(e.tagName.toLowerCase() === 'svg' && e.parentElement.closest('svg')) && e.getClientRects().length)
      .map(e => { const r = drawn(e); return {x: r.left - sr.left, y: r.top - sr.top, w: r.width, h: r.height}; })
      .filter(q => q.w * q.h > sr.width * sr.height * .006 && q.w * q.h < sr.width * sr.height * .5 && !(q.w > sr.width * .9 && q.h > sr.height * .9));
    let lift = 0; { const big = pics.filter(q => q.w * q.h > sr.width * sr.height * .12).sort((a, b) => b.w * b.h - a.w * a.h)[0];
      const tb = items.filter(i => /^(H1|H2|H3|P|LI)$/.test(i.tag)); 
      if (big && tb.length) { const L = Math.min(...tb.map(i => i.x)), Rr = Math.max(...tb.map(i => i.r)), B = Math.max(...tb.map(i => i.b));
        if ((Rr <= big.x + 8 || L >= big.x + big.w - 8) && big.y + big.h - B > sr.height * .22) lift = Math.round(big.y + big.h - B); } }
    let bot = 0; [...s.querySelectorAll('*')].forEach(e => { if (e.closest('aside.notes,.stk,.deco,.pat,.bgpat,.nick,.src,.foot,style,script') || e.tagName.toLowerCase() === 'path') return;
      const cs = getComputedStyle(e), q = e.getBoundingClientRect(); if (!q.width || !q.height || (q.width > sr.width * .9 && q.height > sr.height * .9)) return;
      if (items.some(i => i.el === e) || /^(IMG|SVG)$/i.test(e.tagName) || parse(cs.backgroundColor).a > .3 || parseFloat(cs.borderTopWidth) > 1) bot = Math.max(bot, q.bottom - sr.top); });
    const notes = s.querySelector('aside.notes'); 
    out.push({id: s.id, hpos, head, raster, vector, w: sr.width, h: sr.height, items: items.map(({el, ...x}) => x), pairs,
      layout: s.dataset.layout || '', pics, lift, bot: Math.round(bot), sizes, lines, units: units.length, notes: notes ? notes.textContent.trim().length : 0});
  });
  const fams = new Set();
  document.querySelectorAll('.slide').forEach((s, si) => {
    const sr = s.getBoundingClientRect(), w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT); let n;
    while (n = w.nextNode()) { if (n.textContent.trim() && !n.parentElement.closest('style,script,svg')) fams.add(getComputedStyle(n.parentElement).fontFamily.split(',')[0].trim().replace(/["']/g, '')); }
  });
  return {slides: out, fams: [...fams], faces: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family+' '+f.weight)};
}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 2200, 'height': 1600})
        await pg.goto((d / 'deck.html').resolve().as_uri()); await pg.evaluate('document.fonts.ready')
        data = await pg.evaluate(JS); await b.close(); return data
data = asyncio.run(main())
wc = lambda t: len([w for w in re.split(r'\s+', t) if re.search(r'\w', w)])
bad = 0; nicks = []
heads = sorted(set(s['head'] for s in data['slides'] if s['head']))
if len(heads) > 2: print('ISSUE headings look different across slides:', heads[:4]); bad += 1
def _groups(v, tol):
    g = []
    for x in sorted(v):
        if not g or x - g[-1][-1] > tol: g.append([x])
        else: g[-1].append(x)
    return g
hp = [s['hpos'] for s in data['slides'][1:] if s.get('hpos')]  # the cover is not counted
if len(hp) >= 3:
    gx, gy = _groups([p[0] for p in hp], 8), _groups([p[1] for p in hp], 16)
    if len(gx) > 2: print('ISSUE headings start at different edges (they jump while swiping):', [g[0] for g in gx][:5]); bad += 1
    if len(gy) > 3: print('ISSUE headings sit at different heights (they jump while swiping):', [g[0] for g in gy][:5]); bad += 1
R = sum(s['raster'] for s in data['slides']); V = sum(s['vector'] for s in data['slides'])
if R and V: print(f'ISSUE mixed picture styles: photo/raster in {R}, drawn SVG in {V} places; keep one style'); bad += 1
print('fonts loaded:', sorted(set(data['faces'])))
loaded = {f.rsplit(' ', 1)[0].strip('"\'') .lower() for f in data['faces']}
miss = [f for f in data['fams'] if f.lower() not in loaded and f.lower() not in ('sans-serif', 'serif', 'cursive', 'monospace', 'system-ui', 'fantasy')]
if miss: print('ISSUE fonts not embedded (the text falls back to the viewer\'s system font):', miss[:4], '-> embed them with fonts.py'); bad += 1
html = (d / 'deck.html').read_text(encoding='utf-8')
_vis = re.sub(r'<style.*?</style>|<script.*?</script>|<aside[^>]*notes.*?</aside>|<svg.*?</svg>|<[^>]+>', ' ', html, flags=re.S)
for _m in sorted(set(re.findall(r'\d+ \d{3}(?!\d)', _vis))): print(f"ISSUE number {_m!r} has a plain space: a line break can split it; use a no-break space (U+00A0)"); bad += 1
ext = [u for u in re.findall(r'(?:src|href)\s*=\s*["\']?(https?://[^\s"\'>)]+)|url\(\s*["\']?(https?://[^\s"\')]+)', html) for u in [u[0] or u[1]] if 'w3.org' not in u]
if ext: print('ERROR offline: external URLs', ext[:3]); bad += 1
for s in data['slides']:
    wide = s['w'] >= 1500
    MX, MT, MB = 96, 54, s['h'] - 54
    H1, H2, PM = 56, 220, 40
    if s is data['slides'][0] and (CARD.get('sizes') or {}).get('title'): H2 = max(H2, int(CARD['sizes']['title'] * 1.15))  # the cover may be as large as the reference's
    iss = []; hw = pw = qw = 0; has_nick = False
    for i in s['items']:
        if i['tag'] in ('H1', 'H2'):
            hw += wc(i['text'])
            if not H1 <= i['fs'] <= H2: iss.append(f"h2 {i['fs']:.0f}px")
        elif i['tag'] in ('P', 'LI', 'TD', 'TH', 'H3') and 'nick' not in i['cls'] and 'src' not in i['cls']:
            if i.get('prompt'): qw += wc(i['text'])
            else: pw += wc(i['text'])
            if i['fs'] < (28 if any(c in i['cls'] for c in ('lbl', 'chip', 'cap')) else PM): iss.append(f"text {i['fs']:.0f}px<{PM}")
        if 'nick' in i['cls'] and (nick is None or nick in i['text']): has_nick = i['text']
        if i['x'] < MX - .5 or i['r'] > s['w'] - MX + .5 or i['y'] < MT - .5 or i['b'] > MB + .5: iss.append(f"margins {i['text'][:14]!r}")
        if i['inset'] is not None and i['inset'] < 28: iss.append(f"plate inset {i['inset']:.0f}px {i['text'][:14]!r}")
        if i['over']: iss.append(f"overflow {i['text'][:14]!r}")
        if i['cr'] < (3 if (i['fs'] >= 48 or (i['fs'] >= 38 and i.get('fw', 400) >= 700)) else 4.5) and i['text']: iss.append(f"contrast {i['cr']:.1f} {i['text'][:14]!r}")
    if hw > 8: iss.append(f'heading {hw} words>8')
    if pw > 40: iss.append(f'text {pw} words>40 (one idea per slide; move the rest to the notes)')
    if len(s['sizes']) > 4: iss.append(f"{len(s['sizes'])} font sizes>4 {sorted(s['sizes'])}")
    if s['lines']: iss.append('lines >60 characters: ' + ', '.join(f'{c} {t!r}' for c, t in s['lines'][:2]))
    if s['units'] > 7: iss.append(f"{s['units']} elements>7")
    if s['notes'] < 40: iss.append('no speaker notes (aside.notes)')
    if qw > 45: iss.append(f'prompt/template {qw} words>45')
    if s.get('lift'): iss.append(f"text ends {s['lift']}px above the bottom of the picture beside it: center the text against the picture or make it larger")
    if s is data['slides'][-1] and len(data['slides']) > 3 and pw > 15: iss.append(f'last slide has {pw} words: it must be the closing (thanks / questions / contacts / link, ≤15 words); put the action steps on a next-step slide before it')
    if nick and not has_nick: iss.append('no handle ' + nick)
    nicks.append(has_nick)
    iss += ['overlap ' + p for p in s['pairs']]
    bad += bool(iss); print(s['id'], f'h2 {hw} w | text {pw} w |', '; '.join(iss) or 'ok')
L = [s['layout'] for s in data['slides']]
if not all(L): print('ISSUE some slides have no data-layout attribute'); bad += 1
for k in range(2, len(L)):
    if L[k] and L[k] == L[k-1] == L[k-2]: print(f"ISSUE slides {k-1}-{k+1}: the same layout '{L[k]}' 3 times in a row; alternate layouts"); bad += 1
if len(set(nicks)) > 1: print('ISSUE the handle differs or is missing on some slides:', sorted(set(map(str, nicks)))[:3]); bad += 1
pngs = sorted(d.glob('slide-*.png'))
def empty_band(f):  # longest run of near-empty rows between the first and last content, from pixels
    im = Image.open(f).convert('L'); sm = im.resize((im.width // 4, im.height // 4)); w, h = sm.size; px = sm.load()
    x0, x1 = int(w * .12), int(w * .88)
    from collections import Counter
    bg = Counter(px[x, y] for y in range(h // 6, h - h // 6, 3) for x in range(x0, x1, 3)).most_common(1)[0][0]
    empty = [all(abs(px[x, y] - bg) < 14 for x in range(x0, x1)) for y in range(h)]
    rows = [y for y in range(int(h * .06), int(h * .90)) if not empty[y]]
    best = run = 0
    for y in range(rows[0], rows[-1]) if rows else []:
        run = run + 1 if empty[y] else 0; best = max(best, run)
    return best * 4, im.height
def density(f):  # share of the slide that is not plain background, from pixels
    im = Image.open(f).convert('L').resize((240, 135)); px = list(im.get_flattened_data()) if hasattr(im, 'get_flattened_data') else list(im.getdata())
    from collections import Counter
    bg = Counter(v // 6 for v in px).most_common(1)[0][0]
    return sum(abs(v // 6 - bg) > 1 for v in px) / len(px)
def occupancy(f, gx=16, gy=9):  # share of the safe area's grid cells that hold content, from pixels
    from collections import Counter
    g = Image.open(f).convert('L').resize((320, 180)); px = g.load(); w, h = g.size
    x0, x1, y0, y1 = int(w * .05), int(w * .95), int(h * .07), int(h * .93)
    bg = Counter(px[x, y] for x in range(x0, x1, 2) for y in range(y0, y1, 2)).most_common(1)[0][0]
    cw, ch = (x1 - x0) / gx, (y1 - y0) / gy; n = 0
    for i in range(gx):
        for j in range(gy):
            xs = range(int(x0 + i * cw), int(x0 + (i + 1) * cw)); ys = range(int(y0 + j * ch), int(y0 + (j + 1) * ch))
            if sum(abs(px[x, y] - bg) > 14 for x in xs for y in ys) > len(xs) * len(ys) * .04: n += 1
    return n / (gx * gy)
# title slide: bigger heading than the rest
hs = [x['fs'] for s in data['slides'][1:] for x in s['items'] if x['tag'] in ('H1', 'H2')]
t1 = [x['fs'] for x in data['slides'][0]['items'] if x['tag'] in ('H1', 'H2')] if data['slides'] else []
if hs and t1 and max(t1) < 1.3 * sorted(hs)[len(hs) // 2]: print(f's1 title {max(t1):.0f}px is not much bigger than slide headings ({sorted(hs)[len(hs) // 2]:.0f}px): make the title slide the strongest'); bad += 1
# sizes measured from the reference (card "sizes": {"title": px, "heading": px, "body": px} at 1920 wide)
GR = CARD.get('graphics') or {}  # {"visual_share": share of reference slides with a photo/illustration, "devices": [...]}
if GR.get('visual_share') is not None:
    big = lambda s: any(q['w'] * q['h'] > s['w'] * s['h'] * .04 for q in s.get('pics', []))
    share = sum(big(s) for s in data['slides']) / max(1, len(data['slides']))
    if share < GR['visual_share'] * .7: print(f"ISSUE only {share:.0%} of slides have a picture, the reference has {GR['visual_share']:.0%} (card graphics): add pictures, illustrations or photos where the reference has them"); bad += 1
if GR.get('devices'): print('GRAPHICS: the reference uses: ' + ', '.join(GR['devices']) + ' -> check by eye in compare.png that each device appears in the deck where it fits')
SZ = CARD.get('sizes') or {}
if SZ.get('heading') and hs:
    med = sorted(hs)[len(hs) // 2]
    if abs(med - SZ['heading']) > SZ['heading'] * .25: print(f"ISSUE headings {med:.0f}px vs {SZ['heading']}px in the reference (card sizes): match the reference"); bad += 1
if SZ.get('title') and t1 and abs(max(t1) - SZ['title']) > SZ['title'] * .25: print(f"ISSUE title {max(t1):.0f}px vs {SZ['title']}px in the reference (card sizes): make the title slide as strong as the reference"); bad += 1
bs = [x['fs'] for s in data['slides'][1:-1] for x in s['items'] if x['tag'] in ('P', 'LI', 'TD')]
if SZ.get('body') and bs:
    mb = sorted(bs)[len(bs) // 2]
    if mb < SZ['body'] * .8: print(f"ISSUE body text {mb:.0f}px vs {SZ['body']}px in the reference (card sizes): enlarge the text or cut words, the room is for reading from a screen"); bad += 1
for k, f in enumerate(pngs, 1):
    oc = occupancy(f); need = .55 if k == 1 else .3 if k == len(pngs) else .45
    if oc < need: print(f's{k} slide looks empty: content covers {oc:.0%} of the safe area (need {need:.0%}) -> larger text and pictures, spread them over the slide'); bad += 1
    if density(f) > .7: print(f's{k} slide too dense: less than 30% free space -> fewer elements, more air'); bad += 1
    g, hh = empty_band(f)
    if g > hh * .25: print(f's{k} empty band {g}px inside the slide (between blocks or inside a stretched block): move content up, enlarge it or add a picture'); bad += 1
body = [(k, s['bot'] / s['h']) for k, s in enumerate(data['slides'], 1) if s.get('bot') and s['layout'] not in ('title', 'closing', 'text-picture', 'problem', 'quote')]
if len(body) >= 3:
    med = sorted(v for _, v in body)[len(body) // 2]
    for k, v in body:
        if v < med - .10: print(f's{k} content ends at {v:.0%} of the height, most slides end near {med:.0%}: it floats up, leaving an empty bottom; anchor the body to the same bottom line as the other slides, or enlarge it'); bad += 1
if pngs:
    if card:
        px = []
        for f in pngs: px += list(Image.open(f).convert('RGB').resize((270, 338)).getdata())
        rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
        for h in card:
            c = rgb(h); n = sum(1 for q in px if max(abs(q[k]-c[k]) for k in range(3)) <= 14)
            if n < len(px) * 0.0004: print(f'PALETTE: color {h} barely appears in the PNGs'); bad += 1
        near = lambda q: any(max(abs(q[k]-rgb(h)[k]) for k in range(3)) <= 40 for h in card)
        from collections import Counter
        extra = Counter((q[0]//16*16, q[1]//16*16, q[2]//16*16) for q in px if not near(q)).most_common(3)
        if extra and extra[0][1] > len(px) * 0.01: print('PALETTE: noticeable colors outside the card:', ['#%02X%02X%02X' % e[0] for e in extra if e[1] > len(px) * 0.01])
    th = [Image.open(f).convert('RGB') for f in pngs]; tw = 360; th = [im.resize((tw, int(im.height * tw / im.width))) for im in th]
    cols = 4; rows = -(-len(th) // cols); W = Image.new('RGB', (tw * cols, th[0].height * rows), '#888')
    for k, im in enumerate(th): W.paste(im, ((k % cols) * tw, (k // cols) * th[0].height))
    # icons.png: every picture cut out large, for an eye check (does each one read as its object without the caption?)
    cuts = []
    for k, (s, f) in enumerate(zip(data['slides'], pngs), 1):
        im = Image.open(f).convert('RGB'); sc = im.width / s['w']
        for q in s.get('pics', []):
            pd = 14; c = im.crop((max(0, int((q['x'] - pd) * sc)), max(0, int((q['y'] - pd) * sc)), min(im.width, int((q['x'] + q['w'] + pd) * sc)), min(im.height, int((q['y'] + q['h'] + pd) * sc)))); c.thumbnail((300, 300)); cuts.append((k, c))
    if cuts:
        from PIL import ImageDraw
        cols = 6; IC = Image.new('RGB', (cols * 320, ((len(cuts) + cols - 1) // cols) * 340), '#888'); dr = ImageDraw.Draw(IC)
        for n, (k, c) in enumerate(cuts):
            x, y = (n % cols) * 320 + 10, (n // cols) * 340 + 30; IC.paste(c, (x + (300 - c.width) // 2, y + (300 - c.height) // 2)); dr.text((x, y - 24), f's{k}', fill='white')
        IC.save(d / 'icons.png'); print(f'icons.png ready: {len(cuts)} pictures; look at each: crooked, broken or unrecognizable without its caption -> redraw it simpler or replace it')
    W.save(d / 'contact.png'); print('contact.png ready: look at it (clipped tails, meaning of pictures, space above the handle, one CTA)')
import subprocess
r = subprocess.run([sys.executable, str(Path(__file__).with_name('readable.py')), str(d), '--quiet', '--deck'], capture_output=True, text=True); print(r.stdout.strip() or r.stderr.strip()[-300:]); bad += r.returncode
print('RESULT:', 'issues found' if bad else 'automatic checks passed')
