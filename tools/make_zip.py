#!/usr/bin/env python3
"""Builds dist/podiumforge.zip (the skill folder) for uploading to Claude. Usage: python tools/make_zip.py"""
import zipfile
from pathlib import Path
root = Path(__file__).resolve().parent.parent; src = root / 'skills' / 'podiumforge'; out = root / 'dist' / 'podiumforge.zip'
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(src.rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts: z.write(f, Path('podiumforge') / f.relative_to(src))
print(out, out.stat().st_size // 1024, 'KB')
