#!/usr/bin/env python3
"""deck.html -> deck.pdf: one 1920x1080 page per slide, text stays text (selectable, sharp at any zoom).
Usage: python3 make_pdf.py out"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
d = Path(sys.argv[1])
CSS = """@page { size: 1920px 1080px; margin: 0 }
html, body { margin: 0 !important; padding: 0 !important; background: none !important; }
.slide { margin: 0 !important; break-after: page; page-break-after: always; box-shadow: none !important; }
aside.notes, .present-ui { display: none !important; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1920, 'height': 1080})
        await pg.goto((d / 'deck.html').resolve().as_uri()); await pg.add_style_tag(content=CSS)
        await pg.evaluate('document.fonts.ready'); n = await pg.evaluate("document.querySelectorAll('.slide').length")
        await pg.pdf(path=str(d / 'deck.pdf'), width='1920px', height='1080px', print_background=True, prefer_css_page_size=True)
        await b.close()
    try:
        from pypdf import PdfReader; pages = len(PdfReader(str(d / 'deck.pdf')).pages)
        print(f'pdf ok: {pages} pages' if pages == n else f'PDF ISSUE: {pages} pages for {n} slides (a slide overflows its page)')
    except ImportError:
        print(f'pdf written: {n} slides (install pypdf to verify the page count)')
asyncio.run(main())
