#!/usr/bin/env python3
"""Edit one slide without reading the whole deck.html (it holds base64 fonts and images: tens of thousands of tokens).
  python3 slide.py list <folder>              - one line per slide: number and first words of text
  python3 slide.py get  <folder> N            - prints slide N markup; data: images replaced with [[IMG1]], [[IMG2]]... labels
  python3 slide.py put  <folder> N file.html  - replaces slide N with the file's markup; [[IMGk]] labels are restored
  python3 slide.py add  <folder> N file.html [M] - inserts a NEW slide at position N (later slides shift by 1);
                                                 [[IMGk]] labels refer to the images of slide M (the slide you used as a template)
  python3 slide.py del  <folder> N            - removes slide N (later slides shift back by 1)
  python3 slide.py css  <folder>              - prints only <style> without @font-face (for shared-style edits)
Slide ids (id="sN") and CSS rules bound to them (#sN) are renumbered after add/del.
After put: python3 export.py <folder> N (only this slide) and checks accept.py / check_text.py."""
import re, sys
from pathlib import Path
cmd, d = sys.argv[1], Path(sys.argv[2]); f = d / 'deck.html'; html = open(f, encoding='utf-8', newline='').read()  # keep line endings as they are (CRLF)
SEC = re.compile(r'<section\b[^>]*class="[^"]*\bslide\b[^"]*"[^>]*>.*?</section>', re.S)
secs = list(SEC.finditer(html))
DATA = re.compile(r'data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]+')
def strip(t): return re.sub(r'<[^>]+>', ' ', t)
if cmd == 'list':
    for i, m in enumerate(secs, 1):
        txt = ' '.join(re.sub(r'\s+', ' ', strip(DATA.sub('', m.group(0)))).split()[:10])
        print(f'{i}: {txt}')
elif cmd == 'get':
    m = secs[int(sys.argv[3]) - 1]; imgs = DATA.findall(m.group(0)); s = m.group(0)
    for k, u in enumerate(imgs, 1): s = s.replace(u, f'[[IMG{k}]]', 1)
    sys.stdout.write(s)
elif cmd == 'put':
    n = int(sys.argv[3]); m = secs[n - 1]; new = open(sys.argv[4], encoding='utf-8', newline='').read()
    imgs = DATA.findall(m.group(0))
    for k, u in enumerate(imgs, 1): new = new.replace(f'[[IMG{k}]]', u)
    if '[[IMG' in new: sys.exit('error: the new markup has an image label that the old slide does not have')
    if not SEC.fullmatch(new.strip()): sys.exit('error: the file must contain exactly one <section class="slide" ...>...</section>')
    open(f, 'w', encoding='utf-8', newline='').write(html[:m.start()] + new.strip() + html[m.end():]); print(f'slide {n} replaced')
elif cmd in ('add', 'del'):
    n = int(sys.argv[3])
    if cmd == 'add':
        new = open(sys.argv[4], encoding='utf-8', newline='').read()
        if len(sys.argv) > 5:
            for k, u in enumerate(DATA.findall(secs[int(sys.argv[5]) - 1].group(0)), 1): new = new.replace(f'[[IMG{k}]]', u)
        if '[[IMG' in new: sys.exit('error: image labels left; pass the template slide number M or put new data: images')
        if not SEC.fullmatch(new.strip()): sys.exit('error: the file must contain exactly one <section class="slide" ...>...</section>')
        if n == len(secs) + 1: at = secs[-1].end(); html = html[:at] + new.strip() + html[at:]
        else: at = secs[n - 1].start(); html = html[:at] + new.strip() + html[at:]
    else:
        m = secs[n - 1]; html = html[:m.start()] + html[m.end():]
    k = 0; ren = {}
    def renum(m):
        global k; k += 1; t = m.group(0); o = re.search(r'\bid="s(\d+)"', t[:t.index('>')])
        if not o: return t
        if not (cmd == 'add' and k == n) and o.group(1) != str(k) and o.group(1) not in ren: ren[o.group(1)] = str(k)  # skip the new slide
        return t[:o.start()] + f'id="s{k}"' + t[o.end():]
    html = SEC.sub(renum, html)
    # styles bound to slide ids (#s4 ...) follow their slides
    html = re.sub(r'<style[^>]*>.*?</style>', lambda st: re.sub(r'#s(\d+)\b', lambda x: '#s' + ren.get(x.group(1), x.group(1)), st.group(0)), html, flags=re.S)
    open(f, 'w', encoding='utf-8', newline='').write(html); print(f'slide {n} {"added" if cmd == "add" else "removed"}; now {k} slides')
elif cmd == 'css':
    for st in re.findall(r'<style[^>]*>(.*?)</style>', html, re.S):
        print(re.sub(r'@font-face\s*{[^}]*}', '', st).strip())
