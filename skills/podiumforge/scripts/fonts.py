#!/usr/bin/env python3
"""Embeds fonts (latin + cyrillic) as base64 woff2 into a CSS file. Does NOT print the content.
Usage: python3 fonts.py fonts.css Lora:500,700 Rubik:500,700
Family name = @fontsource package (lower case, hyphens): lora, rubik, shantell-sans, ibm-plex-sans. Needs npm (Node.js)."""
import base64, re, shutil, subprocess, sys
from pathlib import Path
out, specs = sys.argv[1], sys.argv[2:]
root = Path('node_modules/@fontsource')
css_all, n = [], 0
for spec in specs:
    pkg, ws = spec.split(':'); pkg = pkg.lower().replace(' ', '-')
    if not (root / pkg).exists():
        npm = shutil.which('npm') or shutil.which('npm.cmd')  # on Windows npm is npm.cmd
        if not npm: sys.exit('npm not found: install Node.js')
        subprocess.run([npm, 'i', '@fontsource/' + pkg], check=True, capture_output=True)
    for w in ws.split(','):
        src = (root / pkg / f'{w}.css').read_text()
        for blk in re.findall(r'@font-face\s*\{.*?\}', src, re.S):
            f = re.search(r'files/([\w.-]+\.woff2)', blk).group(1)
            if ('-cyrillic-' not in f and '-latin-' not in f) or '-ext-' in f:
                continue
            fam = re.search(r"font-family:\s*'([^']+)'", blk).group(1)
            ur = re.search(r'unicode-range:\s*([^;]+);', blk).group(1)
            b64 = base64.b64encode((root / pkg / 'files' / f).read_bytes()).decode()
            css_all.append("@font-face{font-family:'%s';font-style:normal;font-weight:%s;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s}" % (fam, w, b64, ur))
            n += 1
Path(out).write_text('\n'.join(css_all))
print(f'{out}: {n} font blocks, {Path(out).stat().st_size // 1024} KB (do not read or print the content)')
