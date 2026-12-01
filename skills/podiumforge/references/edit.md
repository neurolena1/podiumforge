# Edits to a finished deck

An edit is not a new build. Do not reread the whole skill and do not open `deck.html` in full: it holds base64 fonts and images, tens of thousands of tokens.

## Order
1. `python3 scripts/slide.py list <folder>` — find the slide (if the user described it in words instead of a number).
2. `python3 scripts/slide.py get <folder> N > sN.html` — markup of this slide only (with its notes), images replaced with `[[IMG1]]` labels.
3. Edit `sN.html`: text, notes, size, color, block order. Leave `[[IMGk]]` labels alone unless you replace the picture.
   - New picture or chart: make it as in `images.md`, put its data: URI in place of the label.
   - **New slide:** take a neighboring slide of the right layout as a template (`get` it), write the new content and notes, keep or replace its `[[IMGk]]` labels, then `slide.py add <folder> N new.html M` (N = position of the new slide, M = the template slide whose images the labels refer to). A slide that is no longer needed: `slide.py del <folder> N`.
   - A change for all slides (color, font, spacing): `slide.py css <folder>`, change the variable or rule in `<style>`.
4. `python3 scripts/slide.py put <folder> N sN.html`.
5. `python3 scripts/export.py <folder> N` — re-export only the changed slides (all after add/del or a shared-style change).
6. Usual checks: `accept.py` and, if text changed, `check_text.py`. Look only at the changed slides by eye.
7. Rebuild `deck.pdf` and `deck.pptx` (`make_pdf.py`, `make_pptx.py`): they are made from the whole deck. The Present button keeps working after edits (run `present.py` again only if it is missing).

## Rules
- Change only what the user asked for; leave other slides alone.
- Text edits follow the same rules as the build: facts and numbers from the user's text, word and element limits, notes updated with the slide.
- In the reply: which slides changed and what was rechecked.
