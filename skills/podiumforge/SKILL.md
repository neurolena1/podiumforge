---
name: podiumforge
description: "Builds 16:9 presentations (1920x1080) from the user's text, article or topic, in the style of a reference image or JSON (or the built-in default style). Works in English and Russian. Writes the talk outline and speaker notes first, then the slides. Output: one HTML file with a Present button (full-screen slide show), PNG per slide, PDF, PPTX with editable text and speaker notes, notes.md. Also edits a finished deck (deck.html): change, add or remove a slide, its text or picture. Not for Instagram carousels, videos or documents."
---

# Podiumforge (router)

This file only routes the work. Each step lives in its own file in `references/`: read a step file when you reach that step, and do not read the others. Scripts in `scripts/` print one line per slide: read their output, not the HTML (it holds base64 fonts and images, hundreds of KB).

## 0. Parse the request (no file reading yet)
Decide these and write them as one line at the start:
- **Reference:** image / JSON / both / none (none → the default style in `assets/`).
- **Text:** the user's ready text, script or article link / topic only (then the material is researched first: `references/text.md`, 2.0).
- **Audience and setting:** who listens and where (big hall, video call, sent as PDF to read). If unknown, assume a live talk on a screen.
- **Images:** the user's own images, screenshots, logos / none; does this app have a built-in image generator.
- **Slide count:** given / not given (count follows the outline).
- **Output:** all by default: deck.html, PNG, PDF, PPTX, notes.md. The user may ask for fewer.
- **Language:** the language of the user's text, unless the user asks for another. Slides and notes are in the same language. Scripts understand English and Russian; for other languages the number-word checks are skipped.

## Route
| Step | When | Read |
|---|---|---|
| 1. Style | always | `references/style.md` |
| 2. Outline, notes, slide text | always: `plan.md` and the notes first, then slides | `references/text.md` |
| 3. Images and charts | if slides will have pictures, diagrams or charts | `references/images.md` |
| 4. Build and export | always | `references/build.md` |
| 5. QA | always, after the build | `references/qa.md` |
| Edits to a finished deck | when asked to change a slide or element: this route instead of steps 1–5 | `references/edit.md` |
| Sources behind the rules | only if the user asks why | `references/facts.md` |

If `references/` or `scripts/` is missing, tell the user and do not rewrite them without permission.

## Questions
At most one question, and only when the result would clearly be wrong without the answer (for example, the audience is unclear and changes everything). If the user said "no questions", decide yourself and say what you chose.

## Reply to the user (short)
What the deck is about, for whom and its structure (one line: type and roles); that deck.html opens in a browser and the Present button (or F) starts the show; what was made and where the files are (deck.html, slides, deck.pdf, deck.pptx, notes.md, sources.md for a topic-only deck); "N slides: one idea each"; what the scripts checked; what was NOT checked (for example, how the PPTX looks in PowerPoint with the fonts installed); where the images come from; which slide is weakest compared to the reference and what still differs from it (from compare.png). Do not write "everything is perfect".
