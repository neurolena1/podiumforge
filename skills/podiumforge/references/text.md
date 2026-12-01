# Step 2. Outline, speaker notes and slide text

A deck supports a talk: the speaker says the details, the slide shows one idea that is caught in 3 seconds. If a slide needs reading, it is a document, not a slide; move the text to the notes.

## 2.0 Topic only (no text from the user)
The facts must still come from somewhere checkable, never from memory.
- **Web search available:** besides the main sources, look for 2–3 checkable numbers or a short table (dates, shares, counts, versions) for big-number and chart slides; if the reference has them, use them. No reliable number → use an icon, a diagram or a timeline instead, never an invented number. Search 3–5 sources, prefer primary ones (official docs and sites, studies, statistics agencies, the author's own page) over aggregators; check the date (prefer the last 2 years for anything that changes). Save to `article.txt` the passages you will use, **word for word**, each block headed by `Source: <title> — <URL>`. Then go on with 2.1 as with a user's article: `source.txt` is excerpts of it, and every number on the slides and in the notes must be in it (`check_text.py --article article.txt`).
- Every product name, version, edition ("Studio", "Pro"), date and qualifier ("preview", "beta", "undo") in the slides and notes must appear in an excerpt in `source.txt`; if the excerpt lacks the word, leave it out. Every slide's main claim must rest on an excerpt in `source.txt`; collect enough passages for that (usually 2–4 per content slide), not one line per source. An example scenario you invent to illustrate ("the agent checks a calendar") is allowed, but say in its speaker notes that it is an example.
- Write `sources.md` in the output folder: one line per source: title, link, the slides that use it. `check_text.py` checks that every link in the material is listed; `make_pptx.py` appends it to `notes.md`. URLs stay out of the slides (at most a short domain on the closing slide).
- **No web search:** build the deck without numbers, dates, names, quotes or claims that need a source (explain how, not how much). Say in the reply that the content is written by you and not checked, and offer to rebuild from the user's article.
- Sources disagree or nothing reliable is found: leave that point out or show it as "estimates differ", and say so in the reply.

## 2.1 Read the source, decide the goal
Read the source in full. Decide: who listens, what they should know or do after the talk, how long the talk is (if the user said it: about 1 slide per 1–2 minutes). Save the source as you got it (the fetched article or the user's text) to `article.txt`. If it is long (a full guide), pick what serves the goal, copy those parts to `source.txt` **word for word** and name them as "Focus:". Never put your own lines, summaries or rounded numbers into `source.txt`: it is what the facts are checked against. Slides in another language than the source: translate the parts you use faithfully (numbers and hedges kept) and save that as `source.txt`; say so in the reply.

## 2.2 Structure: pick the one that serves the goal
Every deck has a beginning that sets up the talk, a middle that delivers the goal and an end that lands it. Pick the structure by the deck's type and give each slide a role:

| Type | Slide roles in order (* = only if the user gave the information) |
|---|---|
| Training, talk, instruction | title → about* → agenda (8+ slides) → problem → content… → summary → next-step → closing |
| Pitch, sales, offer | title → problem → solution → how-it-works → proof* → offer → about* → next-step → closing |
| Report, results | title → summary (key numbers first) → content… → conclusions → next-step → closing |
| Portfolio | title → about* → content (1 work per slide)… → approach → proof* → closing (contacts) |

- **about** — who presents: the speaker, the company or the author of the portfolio, and why to listen to them. Only from what the user gave you (name, role, experience, numbers); never invent it. If it is missing and matters (a talk, a pitch, a portfolio), ask once or skip the slide and say in the reply that it is worth adding.
- **summary** — the 2–3 things to remember, in the words of the main idea. Without it the audience leaves with the last slide, not the point.
- **next-step** — what the audience should do now, concrete (from the source or the user); a CTA (`.cta`) goes here or on the closing slide, at most one.
- **closing** — a separate last slide: questions and contacts or a link (≤15 words); not just "Thank you". It never carries steps or new content: "try it on a short video" is a next-step slide that goes before it. `accept.py` flags a last slide with more than 15 words.
- **proof** — results, numbers, reviews only from the user's material.

## 2.3 Outline first (`plan.md`, outside the output folder)
Work files (`article.txt`, `source.txt`, `plan.md`, build scripts, generated images, fetched pages) live in one hidden folder next to the output: `<output folder name>`'s sibling `.<name>-work` (for `runs/en_v1` it is `runs/.en_v1-work`). Never in `refs/` or the project root, and never mixed into the output folder.

```
Focus: sections "..." (optional)
Type: training / pitch / report / portfolio
Why: <what in the source makes it this type>
Audience: <who listens, where>
Goal: <what the audience should know or do after the talk>
Main idea: <one sentence the audience should remember>
Outline:
- slide 1 [title]: <the topic and the promise>
- slide 2 [about]: <who presents and why listen>
- slide 3 [problem]: <one idea>
...
- slide N-1 [summary]: <2–3 things to remember>
- slide N [closing]: <questions, contacts>
Quotes:
4 | <slide line with a number> | "exact quote from the text"
```
- One idea per slide, written as a sentence. Merge ideas that are too small, split ideas that need two pictures.
- Slide count follows the outline (max 30); a number the user gives wins.
- "Quotes" only for slide lines with numbers and facts.
- `check_text.py` checks the roles: the type's required roles are there, title first, closing last, summary or next-step before the closing.

## 2.4 Speaker notes
For every slide write 2–6 sentences of what the speaker says, in `<aside class="notes">` (step 4). Notes carry the details, examples and caveats that do not fit on the slide. Facts and numbers in the notes also come only from the source.

## 2.5 Slide text (few rules, but strict)
- **Facts and numbers only from the text.** Keep hedges ("about", "up to", "sometimes"). Do not fact-check the user's text.
- **Heading = the takeaway** in plain words, ≤8 words ("Drafts cut reply time to 3 minutes", not "Results").
- **Little text:** ≤40 words on a slide besides the heading; 3–5 elements (bullets, cards, pictures), 7 at most; lines ≤60 characters; no paragraphs. The title slide ≤15 words.
- **Totals:** a sum shown on a slide ("1 + 2 = 3 min") is fine when its parts are on the same slide and in the quote.
- **Numbers as digits:** "6 steps", "3 minutes". In Russian too.
- **Alternate layouts:** do not use the same layout 3 times in a row; mix text + picture, 3 points, steps, big number, before/after, chart, quote.
- Lists of 4+ items, processes and comparisons are better shown as a diagram, steps or a table than as bullets.
