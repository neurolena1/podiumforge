#!/usr/bin/env python3
"""Checks what the skill needs: Python 3.9+, Pillow, Playwright with Chromium, python-pptx, pypdf, Node.js/npm (for fonts.py).
Usage: python3 check_env.py"""
import shutil, subprocess, sys
ok = True
def line(name, good, hint=''):
    global ok; ok &= good; print(('ok   ' if good else 'MISS ') + name + ('' if good else '  -> ' + hint))
line('Python 3.9+', sys.version_info >= (3, 9), 'install Python 3.9 or newer')
try: import PIL; line('Pillow', True)
except ImportError: line('Pillow', False, 'pip install pillow')
try:
    from playwright.sync_api import sync_playwright
    try:
        with sync_playwright() as p: p.chromium.launch().close()
        line('Playwright + Chromium', True)
    except Exception: line('Playwright + Chromium', False, 'python -m playwright install chromium')
except ImportError: line('Playwright', False, 'pip install playwright && python -m playwright install chromium')
try: import pptx; line('python-pptx', hasattr(pptx, 'Presentation'), 'pip install python-pptx')
except ImportError: line('python-pptx', False, 'pip install python-pptx')
try: import pypdf; line('pypdf', True)
except ImportError: line('pypdf (optional, checks the PDF page count)', False, 'pip install pypdf')
line('npm (Node.js, for fonts.py)', bool(shutil.which('npm')), 'install Node.js from nodejs.org')
print('ENV:', 'ready' if ok else 'something is missing (see above)'); sys.exit(0 if ok else 1)
