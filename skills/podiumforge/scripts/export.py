#!/usr/bin/env python3
"""PNG of every .slide in <dir>/deck.html -> <dir>/slide-NN.png.
Usage: python3 export.py out        - all slides
       python3 export.py out 3 7    - only slides 3 and 7 (after an edit)"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
d = Path(sys.argv[1]); only = {int(x) for x in sys.argv[2:]}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 2200, 'height': 1600})
        await pg.goto((d / 'deck.html').resolve().as_uri()); await pg.evaluate('document.fonts.ready')
        n = 0
        for i, el in enumerate(await pg.query_selector_all('.slide'), 1):
            if only and i not in only: continue
            await el.screenshot(path=str(d / f'slide-{i:02d}.png')); n += 1
        await b.close(); print('export ok:', n, 'slides')
asyncio.run(main())
