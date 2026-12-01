#!/usr/bin/env python3
"""Adds the presenting mode to deck.html (run it again any time: it replaces its previous version).
In the browser: the "Present" button in the corner (or F) shows one slide at a time, scaled to the screen, in full screen;
→ / Space / click = next, ← = back, Home / End, Esc = exit; swipe on touch screens; a slide counter at the bottom.
Ctrl+P prints one slide per page (1920x1080, no gaps), so "Save as PDF" in the browser also works.
Usage: python3 present.py out"""
import re, sys
from pathlib import Path
f = Path(sys.argv[1]) / 'deck.html'; h = f.read_text(encoding='utf-8')
lang = (re.search(r'<html[^>]*\blang="([a-z]+)', h) or [None, 'en'])[1]
label = {'ru': 'Показ', 'uk': 'Показ'}.get(lang, 'Present')
CSS = """<style id="pf-present">
.pf-btn{position:fixed;top:16px;right:16px;z-index:99;font:700 18px/1 system-ui,sans-serif;padding:12px 18px;border:0;border-radius:24px;background:#111;color:#fff;cursor:pointer;opacity:.85}
.pf-btn:hover{opacity:1}
.pf-count{display:none;position:fixed;bottom:12px;left:50%;transform:translateX(-50%);z-index:99;font:600 14px system-ui,sans-serif;color:#999}
body.pf-on{background:#000!important;padding:0!important;margin:0!important;overflow:hidden!important}
body.pf-on .slide{display:none!important;position:fixed!important;left:50%!important;top:50%!important;margin:0!important;transform:translate(-50%,-50%) scale(var(--pf-k,1))!important;transform-origin:center!important}
body.pf-on .slide.pf-cur{display:flex!important}
body.pf-on .pf-btn{display:none}
body.pf-on .pf-count{display:block}
@media print{@page{size:1920px 1080px;margin:0}html,body{margin:0!important;padding:0!important;background:none!important}
.slide{margin:0!important;break-after:page;page-break-after:always;box-shadow:none!important}.present-ui,aside.notes{display:none!important}}
</style>"""
JS = """<button class="pf-btn present-ui" type="button">▶ LABEL</button><div class="pf-count present-ui"></div>
<script id="pf-present">(()=>{const S=[...document.querySelectorAll('.slide')],B=document.body,btn=document.querySelector('.pf-btn'),cnt=document.querySelector('.pf-count');let i=0,x0=null;
const fit=()=>B.style.setProperty('--pf-k',Math.min(innerWidth/1920,innerHeight/1080));
const show=()=>{fit();S.forEach((s,k)=>s.classList.toggle('pf-cur',k===i));cnt.textContent=(i+1)+' / '+S.length;};
const go=d=>{i=Math.max(0,Math.min(S.length-1,i+d));show();};
const start=()=>{B.classList.add('pf-on');show();if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen().catch(()=>{});};
const stop=()=>{B.classList.remove('pf-on');if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});};
btn.addEventListener('click',start);
addEventListener('keydown',e=>{const on=B.classList.contains('pf-on');
 if(!on){if(e.key==='f'||e.key==='F'){start();}return;}
 if(['ArrowRight','ArrowDown',' ','PageDown','Enter'].includes(e.key)){e.preventDefault();go(1);}
 else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(e.key)){e.preventDefault();go(-1);}
 else if(e.key==='Home'){i=0;show();}else if(e.key==='End'){i=S.length-1;show();}else if(e.key==='Escape'){stop();}});
addEventListener('click',e=>{if(B.classList.contains('pf-on')&&!e.target.closest('a,button'))go(e.clientX<innerWidth/3?-1:1);});
addEventListener('touchstart',e=>{x0=e.touches[0].clientX;},{passive:true});
addEventListener('touchend',e=>{if(x0===null||!B.classList.contains('pf-on'))return;const dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40)go(dx<0?1:-1);x0=null;});
addEventListener('resize',()=>{if(B.classList.contains('pf-on'))fit();});
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement&&B.classList.contains('pf-on'))B.classList.remove('pf-on');});})();</script>""".replace('LABEL', label)
h = re.sub(r'<style id="pf-present">.*?</style>', '', h, flags=re.S)
h = re.sub(r'<button class="pf-btn present-ui".*?</script>', '', h, flags=re.S)
h = h.replace('</head>', CSS + '</head>', 1).replace('</body>', JS + '\n</body>', 1)
f.write_text(h, encoding='utf-8'); print('presenting mode added: button "' + label + '" or F; Ctrl+P prints one slide per page')
