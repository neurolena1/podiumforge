# Step 1. Style → card `card.json`

One reference = one card = one deck. Do not mix styles.

## There is a reference
- **JSON:** use it as is, do not invent anything.
- **Image:** build `card.json`: background, accents, text color, corners, outlines, layouts seen in the reference (title, agenda, text + picture, 3 points, steps, chart, comparison, quote, closing…), decoration, fonts (must support the language, e.g. Cyrillic for Russian), illustration style. Take colors with a PIPETTE from the file (PIL, most frequent exact pixels), not by eye. If the user is around, show the card in one line.
- **Both:** numbers from the JSON, character and composition from the image.

## No reference
1. If the user described a style in words, build the card from the description.
2. Otherwise use the default style: `assets/default-card.json` (ready card, no pipette needed) and, to see it, `assets/default-style.jpg`. Say in the reply that the default style was used.

## Required in the card
- `colors`: a LIST of hex strings, `["#F4EFE5", "#22211F"]`, not an object with names: every color that will appear on slides (used by the palette check). Keep the 60-30-10 balance: background ~60%, a secondary structural color ~30%, one accent ~10%. One accent color per slide.
- `illustration_style`: one value for the whole deck.
- `layouts`: the layout types you will use (the `data-layout` names in step 4).
- One heading look for the whole deck: case, alignment, with or without an underline or plate.
- `graphics`: count in the reference how many slides have a photo or illustration (`visual_share`, 0–1) and list the graphic devices it uses (`devices`: big numbers, icons in circles, numbered circles, check marks, charts, tables, timeline, decorative shapes, pictures bleeding to the edge). The deck must use the same devices where the content fits, and about the same share of picture slides (`accept.py` flags less than 70% of it).
- `sizes` measured on the reference and scaled to a 1920 px wide slide: `{"title": px, "heading": px, "body": px}` (measure cap height or line height in pixels, scale by 1920 / reference slide width). `accept.py` compares headings with it.
- `composition`: for each layout in the reference, where the text and the picture sit and how much of the slide each takes (for example "title: photo right 55%, title left, 2 lines, huge"; "content: heading top-left, 3 cards across the full width"). Copy these proportions, not only the colors.

## Match the reference, not only its colors
Before building all slides, build slides 1–3, run `python3 scripts/compare.py <folder> <reference>` and look at `compare.png`: name 3 differences in composition, sizes, density, picture style and decoration, fix them, then build the rest the same way.

Save `card.json` outside the output folder and pass it to `accept.py --card`.
