#!/usr/bin/env python3
"""Puts the reference next to the deck's slides for an eye check: compare.png (reference on the left, slides 1-3 on the right).
Usage: python3 compare.py <folder> <reference image> [slide numbers, default 1 2 3]
Look at compare.png and name 3 differences in composition, sizes, density and decoration; fix them before handing over."""
import sys
from pathlib import Path
from PIL import Image
d = Path(sys.argv[1]); ref = Image.open(sys.argv[2]).convert('RGB'); nums = [int(x) for x in sys.argv[3:]] or [1, 2, 3]
H = 1080; ref = ref.resize((int(ref.width * H / ref.height), H)) if ref.height > ref.width * .4 else ref.resize((1920, int(ref.height * 1920 / ref.width)))
slides = [Image.open(d / f'slide-{n:02d}.png').convert('RGB').resize((960, 540)) for n in nums if (d / f'slide-{n:02d}.png').exists()]
col_h = 540 * len(slides) + 20 * (len(slides) - 1)
r = ref.resize((int(ref.width * col_h / ref.height), col_h)) if ref.height >= ref.width * .6 else ref.resize((960, int(ref.height * 960 / ref.width)))
W = Image.new('RGB', (r.width + 40 + 960, max(col_h, r.height)), '#888')
W.paste(r, (0, 0))
for k, s in enumerate(slides): W.paste(s, (r.width + 40, k * 560))
W.thumbnail((2400, 2400)); W.save(d / 'compare.png'); print('compare.png: reference left, slides', nums, 'right; name 3 differences and fix them')
