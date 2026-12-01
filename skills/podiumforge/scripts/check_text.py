#!/usr/bin/env python3
"""Checks deck text against the user's text (the truth of the user's text itself is not checked).
Usage: python3 check_text.py out --source source.txt --plan plan.md
plan.md (outside the output folder), sections:
  Focus: ... (optional)   Type: ...   Why: ...   Audience: ...   Main idea: ...
  Outline:          - slide N: the one idea of slide N (the slide must show it)
  Quotes:           N | line from the slide | "exact quote from the text"  - only for lines with numbers and facts
Checks: plan.md sections; each outline idea on its slide; quotes present in the text; numbers on slides and in speaker notes
present in the text; hedges kept; at most one CTA (.cta), on the last slide; title slide <=15 words; numbers as digits;
paragraphs of the text that made it neither to the slides nor to the notes. Language (English/Russian) from the source."""
import asyncio, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
a = sys.argv[1:]; d = Path(a[0])
src = Path(a[a.index('--source') + 1]).read_text(encoding='utf-8')
plan = Path(a[a.index('--plan') + 1]).read_text(encoding='utf-8') if '--plan' in a else ''
art = Path(a[a.index('--article') + 1]).read_text(encoding='utf-8') if '--article' in a else ''
tok = lambda s: re.findall(r'\w+', s.lower().replace('ё', 'е'))
cyr = len(re.findall(r'[а-яё]', src.lower())); lat = len(re.findall(r'[a-z]', src.lower()))
LANG = 'ru' if cyr > lat else 'en'

if LANG == 'ru':
    NUM = {'два': 2, 'две': 2, 'три': 3, 'четыр': 4, 'пят': 5, 'шест': 6, 'семь': 7, 'восем': 8, 'девят': 9, 'десят': 10,
           'одиннадцат': 11, 'двенадцат': 12, 'тринадцат': 13, 'четырнадцат': 14, 'пятнадцат': 15, 'шестнадцат': 16, 'семнадцат': 17,
           'восемнадцат': 18, 'девятнадцат': 19, 'двадцат': 20, 'тридцат': 30, 'сорок': 40, 'пятидесят': 50, 'шестидесят': 60,
           'семидесят': 70, 'восьмидесят': 80, 'девяносто': 90, 'сто': 100,
           'один': 1, 'одна': 1, 'одну': 1, 'одно': 1, 'одного': 1, 'одной': 1, 'одном': 1, 'одним': 1, 'одному': 1}
    ONE = {'один', 'одна', 'одну', 'одно', 'одного', 'одной', 'одном', 'одним', 'одному'}
    EXACT = ONE | {'два', 'две', 'три', 'сто', 'семь'}
    ORD = ('перв', 'втор', 'трет', 'четвёрт', 'четверт', 'пят', 'шест', 'седьм', 'восьм')
    HEDGE = ['иногда', 'около', 'примерно', 'почти', 'часто', 'обычно', 'меньше', 'больше', 'до', 'от', 'а то и', 'не всегда', 'как правило']
    TITLE = r'(как\s|введение|о том|про\s|\d+\s+(советов|правил|способов)\s+(про|о)\s)'
else:
    NUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
           'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17,
           'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60,
           'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100}
    ONE = {'one'}  # "one of", "one prompt" read naturally: not flagged
    EXACT = set(NUM)
    ORD = ('first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth')
    HEDGE = ['sometimes', 'about', 'around', 'approximately', 'roughly', 'almost', 'often', 'usually', 'less', 'more',
             'up to', 'from', 'or even', 'not always', 'as a rule', 'may']
    TITLE = r'(how\s+(to|i|we)\s|introduction|about\s|\d+\s+(tips|rules|ways)\s+(on|about|for)\s)'

def nums(text):
    out = set()
    for t in tok(text):
        if t.isdigit(): out.add(int(t)); continue
        for k, v in NUM.items():
            if t == k or (k not in EXACT and t.startswith(k)): out.add(v); break
    return out
MARK = lambda t: re.fullmatch(r'(?i)((step|prompt|tip|part|шаг|промпт|совет|пункт|часть)\s*)?\d{1,2}[.)]?|\d{1,2}\s*/\s*\d{1,2}', t.strip())  # list markers and labels like "Step 2"
bad = 0
def warn(m):
    global bad; bad += 1; print('TEXT:', m)
sset = ' ' + ' '.join(tok(src)) + ' '; snums = nums(src)

async def slides():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 2200, 'height': 1600})
        await pg.goto((d / 'deck.html').resolve().as_uri()); await pg.evaluate('document.fonts.ready')
        r = await pg.evaluate("""() => [...document.querySelectorAll('.slide')].map(s => { const o = [], w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT); let n;
          while (n = w.nextNode()) { const t = n.textContent.replace(/\\s+/g, ' ').trim(); if (t && !n.parentElement.closest('style,script,title,aside.notes')) o.push(t); }
          const nt = s.querySelector('aside.notes');
          return {lines: o, notes: nt ? nt.textContent.replace(/\\s+/g, ' ').trim() : '', cta: s.querySelectorAll('.cta').length, ctat: [...s.querySelectorAll('.cta')].map(e => e.innerText.replace(/\\s+/g, ' ').trim())}; })""")
        await b.close(); return r
SL = asyncio.run(slides()); N = len(SL)
body = lambda i: [t for t in SL[i - 1]['lines'] if not re.fullmatch(r'@\w+', t) and not t.lower().startswith(('source', 'источник'))
                  and not MARK(t) and t not in SL[i - 1]['ctat']]

# plan.md: section names in English (Russian names also accepted)
NAMES = {'type': 'type|тип', 'why': 'why|почему', 'main': 'main idea|главная мысль', 'payload': 'outline|payload|план слайдов|начинка', 'aud': 'audience|аудитория', 'goal': 'goal|цель',
         'hooks': 'hooks|хуки', 'quotes': 'quotes|цитаты', 'focus': 'focus|фокус'}
ALL = '|'.join(NAMES.values())
def section(key):
    m = re.search(r'(?ims)^\s*(?:' + NAMES[key] + r')\s*:(.*?)(?=^\s*(?:' + ALL + r')\s*:|\Z)', plan)
    return m.group(1) if m else None
if not plan: warn('no plan.md (--plan)')
else:
    for k, nm in (('type', 'Type'), ('why', 'Why'), ('payload', 'Outline')):
        if section(k) is None or not section(k).strip(): warn(f'plan.md: no "{nm}:" section')
    OUT = re.findall(r'(?im)^\s*-\s*(?:slide|слайд)\s*(\d+)\s*(?:\[([\w -]+)\])?\s*:\s*(.+)$', section('payload') or '')
    roles = {int(n): r.strip().lower() for n, r, _ in OUT if r}
    if section('goal') is None: warn('plan.md: no "Goal:" section (what the audience should know or do after the talk)')
    if OUT and not roles: warn('plan.md: give each outline slide a role, e.g. "- slide 1 [title]: ..." (see text.md 2.2)')
    elif roles:
        ty = (section('type') or '').lower()
        need = (['title', 'problem', 'solution', 'next-step', 'closing'] if re.search(r'pitch|sales|offer|питч|продаж|оффер', ty) else
                ['title', 'summary', 'next-step', 'closing'] if re.search(r'report|result|отч', ty) else
                ['title', 'content', 'closing'] if re.search(r'portfolio|портфолио', ty) else
                ['title', 'summary|next-step', 'closing'])
        have_r = set(roles.values())
        for r in need:
            if not any(x in have_r for x in r.split('|')): warn(f'structure: no [{r}] slide for this type of deck (see text.md 2.2)')
        if roles.get(1) and roles[1] != 'title': warn('structure: slide 1 should be [title]')
        if N in roles and roles[N] != 'closing': warn(f'structure: the last slide should be [closing], now [{roles[N]}]')
        cl = [n for n, r in roles.items() if r == 'closing']
        if cl and not any(r in ('summary', 'next-step') and n < min(cl) for n, r in roles.items()): warn('structure: put a [summary] or [next-step] slide before the closing')
    for n, _r, item in OUT:
        n = int(n); it = [t for t in tok(item) if len(t) > 3]
        if n > N: warn(f'plan.md: there is no slide {n}'); continue
        have = set(tok(' '.join(SL[n - 1]['lines'])))
        if it and sum(t in have for t in it) < .5 * len(it): warn(f'payload not on slide {n}: "{item[:50]}"')

# quotes for lines with numbers and facts
rows = []
for ln in (section('quotes') or '').splitlines():
    p = [x.strip() for x in ln.split('|')]
    if len(p) >= 3 and p[0].isdigit(): rows.append((int(p[0]), p[1], p[2].strip('«»"“” ')))
cov = {}; derived = set()
from itertools import combinations
def sums(v):  # a total shown on a slide (1 + 2 = 3 min) is fine when its parts are in the quote
    v = sorted(v | {1}); return {sum(c) for k in (2, 3) for c in combinations(v, k)}
for n, ph, q in rows:
    frags = [f for f in re.split(r'\s*(?:…|\.\.\.)\s*', q) if tok(f)]  # several quote fragments joined with "..."
    if not frags or any(' ' + ' '.join(tok(f)) + ' ' not in sset for f in frags): warn(f'slide {n}: quote not found in the text: "{q[:50]}"'); continue
    extra = nums(re.sub(r'^\s*\d{1,2}\.\s', '', ph)) - nums(q) - {1}
    ok_sum = extra & sums(nums(q)); derived |= ok_sum; extra -= ok_sum
    if extra: warn(f'slide {n}: numbers {sorted(extra)} in "{ph[:40]}" are not in the quote')
    miss = [h for h in HEDGE if re.search(r'\b' + h + r'\b', q.lower()) and not re.search(r'\b' + h + r'\b', ph.lower())]
    if miss and nums(ph): warn(f'slide {n}: hedge {miss} from the quote is lost: "{ph[:40]}"')
    cov.setdefault(n, set()).update(tok(ph))

for i in range(1, N + 1):
    lines = body(i)
    for t in lines:  # a line with a number needs a quote
        if re.search(r'\d', re.sub(r'^\d{1,2}\.\s', '', t)):  # a list marker "1. ..." does not count
            tt = tok(t)
            if sum(x in cov.get(i, set()) for x in tt) < .85 * len(tt): warn(f'slide {i}: line with a number has no quote in plan.md: "{t[:50]}"')
    own = sorted({x for x in (int(m) for m in re.findall(r'\d+', ' '.join(re.sub(r'^\d{1,2}\.\s', '', t) for t in lines))) if x not in snums | derived | {1}})
    if own: warn(f'slide {i}: numbers {own} are not in the user\'s text')
    w = len(tok(' '.join(lines)))
    if i == 1 and w > 15: warn(f'slide 1 (title): {w} words, max 15')
    words = sorted({x for x in tok(' '.join(lines)) if not x.isdigit() and nums(x) and x not in ONE})
    words += [tok(t)[0] for t in lines if tok(t) and tok(t)[0].startswith(ORD) and re.match(r'^\w+\s*[—:-]', t)]  # "Second — ..." as a heading
    if words: warn(f'slide {i}: numbers as words {words[:4]}, use digits (6, 12th, 1 time)')
    if i == 1 and lines and re.match(TITLE, lines[0].lower()):
        warn(f'slide 1: looks like a title, not a hook: "{lines[0][:40]}"')
ctas = [i for i in range(1, N + 1) if SL[i - 1]['cta']]
if sum(SL[i - 1]['cta'] for i in ctas) > 1 or (ctas and ctas != [N]): warn(f'a CTA (.cta) is optional, but at most one and only on the last slide; now on slides {ctas}')
for i in range(1, N + 1):
    extra = sorted({int(m) for m in re.findall(r'\d+', SL[i - 1]['notes'])} - snums)
    if extra: warn(f'slide {i} notes: numbers {extra} are not in the user\'s text')

# coverage: a paragraph counts if one of its sentences is almost fully there (>=60% of word stems) or >=40% of the paragraph is on slides or in the caption
stem = lambda ts: {t[:5] for t in ts if len(t) > 3}
cap = tok((d / 'caption.md').read_text(encoding='utf-8')) if (d / 'caption.md').exists() else []
have = stem(tok(' '.join(' '.join(s['lines']) + ' ' + s['notes'] for s in SL)) + cap)
for para in re.split(r'\n\s*\n', src):
    ps = [t[:5] for t in tok(para) if len(t) > 3]
    if len(ps) < 4 or sum(t in have for t in ps) >= .4 * len(ps): continue
    if any(len(ss) >= 3 and sum(t in have for t in ss) >= .6 * len(ss) for ss in ([t[:5] for t in tok(x) if len(t) > 3] for x in re.split(r'(?<=[.!?…])\s+', para))): continue
    warn(f'paragraph made it neither to the slides nor to the notes: "{para.strip()[:60]}"')
for f in ():
    if (d / f).exists():
        t = re.sub(r'@\w+', '', (d / f).read_text(encoding='utf-8')); t = re.sub(r'(?im)^\s*(slide\s*|слайд\s*)?\d+[.):]\s*', '', t); t = re.sub(r'(?i)(slide|слайд)\s*\d+', '', t)
        extra = sorted(set(int(m) for m in re.findall(r'\d+', t)) - snums)
        if extra: warn(f'{f}: numbers {extra} are not in the user\'s text')
TR = re.search(r'(?im)^\s*(focus|фокус)\s*:.*(translat|перевод)', plan + '\n' + src)
if art and TR: print('TEXT: note: source.txt is a translation, word-for-word check against the article skipped; check the translation by eye')
elif art:  # source.txt must be excerpts of the article, word for word (your own lines never go there)
    aset = ' ' + ' '.join(tok(art)) + ' '
    for para in re.split(r'\n\s*\n', src):
        for sent in re.split(r'(?<=[.!?…])\s+', para):
            t = tok(sent)
            if len(t) >= 5 and not re.match(r'(?i)\s*(focus|фокус)\s*:', sent) and ' ' + ' '.join(t) + ' ' not in aset:
                warn(f'source.txt: not in the article word for word: "{sent.strip()[:60]}"')
elif not re.search(r'(?im)^\s*(focus|фокус)\s*:.*(translat|перевод)', plan):
    print('TEXT: note: pass --article article.txt (the article as fetched) to check that source.txt is quoted word for word')
urls = sorted(set(u.rstrip('.,;)') for u in re.findall(r'https?://\S+', art + '\n' + src)))
if urls:  # material found on the web: slides and notes must not add qualifiers the excerpts lack
    RISKY = r'\b(beta|preview|studio|undo|free|unlimited|guarantee\w*|automatic\w*|instant\w*|real-time|fully|announced|launched|бета|превью|отмен\w*|бесплатн\w*|мгновенн\w*|автоматическ\w*|анонсировал\w*)\b'
    mine = ' '.join(' '.join(s['lines']) + ' ' + s['notes'] for s in SL).lower()
    miss = sorted({m.group(0) for m in re.finditer(RISKY, mine)} - {m.group(0) for m in re.finditer(RISKY, src.lower())})
    if miss: warn(f'slides or notes use {miss} but source.txt excerpts do not: add the excerpt that says it, or remove the word')
if urls:  # material found on the web: every source must be listed in sources.md
    sm = (d / 'sources.md').read_text(encoding='utf-8') if (d / 'sources.md').exists() else ''
    if not sm: warn('sources.md is missing: list every source (title, link, which slides use it)')
    else:
        for u in urls:
            if u not in sm: warn(f'sources.md: missing {u}')
print('TEXT:', f'[{LANG}]', 'issues found' if bad else 'ok'); sys.exit(1 if bad else 0)
