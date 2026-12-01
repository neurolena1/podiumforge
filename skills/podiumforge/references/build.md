# Step 4. Build and export

## Format
16:9, 1920×1080 px. Safe zone 5%: no important content closer than 96 px to the sides and 54 px to the top and bottom (full-bleed backgrounds and decoration may go to the edge).

## Type and layout
- At most 4 font sizes per slide: display heading, subheading, body, caption. Body ≥40 px (about 20 pt) is the floor, not the target: take the sizes from the card (`sizes`, measured on the reference); without them use heading ~100 px, body ~52 px; for a big hall body ≥56 px (28 pt). Captions, labels and chart text ≥28 px (class `.lbl`, `.cap`, `figcaption` or text inside SVG).
- Sizes and spacing on one scale (multiples of 8 px).
- **One bottom line.** On content slides the body (cards, steps, diagram) ends at the same bottom margin as on the other slides, and the heading sits at the same top position. A sparse slide gets larger elements or one more element, never a thin strip floating in the middle with empty space under it.
- **Fill the slide.** Content spreads over the safe area: large heading, large pictures (a picture usually takes 35–50% of the slide or bleeds to the edge), text at the reference's size. Free space comes from margins and gaps, not from an empty half of the slide. `accept.py` flags a slide whose content covers less than 45% of the safe area (55% for the title, 30% for the last slide).
- **Never break inside a unit:** numbers with a thousands separator (`10\u00a0000`), a number with its unit or sign, and hyphenated terms (`JSON‑RPC`, `USB‑C`, `AI‑agent`) are written with no-break characters (U+00A0 no-break space, U+2011 non-breaking hyphen) or wrapped in `white-space:nowrap`. Check long headings on the screenshots: no line ends with half a term. `accept.py` flags a plain space inside a number like `10 000`.
- **Text beside a picture:** the text block sits vertically centered against the picture (or as tall as it); it does not hang at the top with empty space under it. `accept.py` flags text that ends more than 22% of the slide height above the bottom of the picture beside it. If the text is short, make it bigger or center it.
- **Title slide = the strongest slide (the title as large as the card's `sizes.title`, the whole cover composition of the reference: top meta row, stickers, big visual):** repeat the reference's cover composition; a big visual (generated image, photo or illustration) on 35–60% of the slide or full-bleed; the title at least 1.3× the size of slide headings (`accept.py` checks); ≤15 words.
- Group what belongs together (proximity); the eye enters top-left and moves right-down, so put the heading there and the main element along that path.

## Order
1. `python3 scripts/fonts.py fonts.css Name:weights …`: fonts (latin + cyrillic) embedded into the CSS. Embed every font you use; no system fonts (Arial, Georgia, Segoe…). Read only the script's final line.
2. One `deck.html`: `<section class="slide" id="sN" data-layout="title|agenda|text-picture|points|steps|number|before-after|chart|table|quote|closing">`, headings h1 (title slide) / h2, text p/li, cards `.card` or `.box`, CTA `.cta` (optional), and in every slide `<aside class="notes">…</aside>` with the speaker notes (hidden by CSS: `aside.notes{display:none}`). Colors and sizes in `:root`. `<html lang="en">` or `lang="ru"`.
3. Slides are stacked one under another (that is what the scripts read). Do not write your own presenting mode: step 6 adds it.
4. Flow layout inside a slide (flex or grid), spacing via padding and gap; only decoration (`.stk`/`.deco`) and the optional footer are absolute.
5. `python3 scripts/export.py <folder>` → `slide-NN.png`.
6. After QA (step 5): `python3 scripts/present.py <folder>` adds the presenting mode to `deck.html`: a "Present" button in the corner (or F), full screen, one slide at a time, arrows / click / swipe, Esc to exit; Ctrl+P in the browser then prints one slide per page. Then `python3 scripts/make_pdf.py <folder>` → `deck.pdf` (one page per slide, real text) and `python3 scripts/make_pptx.py <folder>` → `deck.pptx` (slide pictures with editable text boxes on top and the speaker notes) + `notes.md`. `make_pptx.py --flat` makes picture-only slides that look exactly like the PNG. Tell the user which fonts `make_pptx.py` lists: they need them installed to edit the text in PowerPoint without font substitution.

## Don't
Paragraphs on slides, more than 7 elements, the same layout 3 times in a row, 3D charts, text inside images, external fonts or links (the file must open offline), `overflow:hidden` to hide overflow.
