# Step 5. QA (in order, cheap first)

Working files live outside the output folder: `plan.md`, `card.json`, `source.txt`.

## 1. Text: `check_text.py`
`python3 scripts/check_text.py <folder> --source source.txt --plan plan.md --article article.txt`
Catches: lines of `source.txt` that are not in `article.txt` word for word (skip `--article` only for a translation, and say so in "Focus:"); missing plan.md sections (Goal included); a deck structure that does not fit its type (roles in the outline: title first, closing last, summary or next-step before it, the type's required roles; see `text.md` 2.2); an outline idea not on its slide; a line with a number without a quote; a quote not found in the text; numbers on slides or in the notes that are not in the text; a lost hedge; more than one CTA or a CTA not on the last slide; numbers written as words; a long title slide; a paragraph of the text that made it neither to the slides nor to the notes.

## 2. Design and readability: `accept.py`
`python3 scripts/accept.py <folder> --card card.json [--nick @handle]`
Catches per slide: heading >8 words, >40 words of text, body <40 px, more than 4 font sizes, lines >60 characters, more than 7 elements, missing speaker notes, the 5% safe zone, overlaps, overflow, contrast, clipped or tiny SVG pictures, too dense (<30% free space), looks empty (content on <45% of the safe area, 55% for the title, 30% for the last slide), large empty bands and an empty bottom; a title not bigger than slide headings; headings far from the reference's size (card `sizes`); for the deck: missing `data-layout`, the same layout 3 times in a row, fonts not embedded, mixed heading looks or picture types, palette vs card; then `readable.py`: text size and contrast from real pixels, text on busy backgrounds.
Fix until both scripts say "ok".
**Fixes are targeted:** by the slide numbers in the remarks (`sN …`). If you build with your own script, fix the script and rebuild; if you edit the HTML, use `slide.py get/put` (see `edit.md`). Re-export only those slides, then run the checks again. Never open the whole `deck.html`.

## 3. By eye
- Graphic devices from the card (`graphics.devices`): each is used somewhere it fits (big numbers, icons, numbered circles, charts, photos). A deck that is only text and headings next to a rich reference is not done.
- `python3 scripts/compare.py <folder> <reference>` (skip without a reference): the slides must look like they belong to the reference: same sizes, density, picture style and decoration. Name the differences you still see in the reply.
Scripts do not see meaning or crookedness inside pictures, so this step is mandatory.
- First `contact.png`, then `icons.png` (each picture large: crooked or unrecognizable → redraw or replace). Then every slide with a picture or chart at full size.
- Can the idea of each slide be caught in 3 seconds? Would the deck make sense with the notes read aloud?
- Does the deck reach its Goal from `plan.md`: after the summary and next-step slides, would the audience know what to do?
- Pictures in one style, showing the idea? No people, text or artifacts in generated images?
- Charts: numbers from the source, labels readable, one accent?
- Does it feel like the reference?

## 4. Export and check the files
Run `present.py`, `make_pdf.py` and `make_pptx.py` (step 4). `make_pdf.py` must report as many pages as slides. Open 1–2 pages of the PDF and, if you can render PPTX (LibreOffice: `soffice --headless --convert-to pdf --outdir /tmp deck.pptx`, never into the output folder: it would overwrite deck.pdf), compare one slide with its PNG: text boxes in place, no doubled text.
Name anything you did not fix or check in the reply.
