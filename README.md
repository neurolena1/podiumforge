# Podiumforge

**English** · [Русский](README.ru.md)

An Agent Skill that turns your text, an article or a topic into a ready 16:9 presentation in the style of any reference. You get one HTML file you can present right from the browser, a PNG per slide, a PDF and a PowerPoint file with editable text and speaker notes. It works in English and Russian.

<p align="center">
  <img src="examples/en-red/contact.png" alt="Example deck, red style, English" width="49%">
  <img src="examples/ru-lime/contact.png" alt="Example deck, lime style, Russian" width="49%">
</p>

You give the agent your text (or a link) and, if you like, a reference image. The agent:

1. Takes the colors, fonts and layouts from the reference. Without a reference it uses the built-in doodle style.
2. Decides the deck type (talk, instruction, pitch, portfolio, report) and its goal, and plans the structure for it: title, about the speaker or company (only if you give that information), agenda, one idea per slide, key takeaways, next step, closing.
3. Writes the outline and the speaker notes first, then the slides.
4. Builds the slides in HTML and exports PNG, PDF and PPTX.
5. Runs scripts that check: facts and numbers come only from your text, the structure fits the deck type, words and elements per slide, line length, font sizes, free space, the safe zone, contrast, overlaps, speaker notes. Then it looks at every slide itself.

## What you get

| File | What it is |
|---|---|
| `deck.html` | One self-contained file. Open it in a browser and press **▶ Present** (or F): full screen, one slide at a time, arrows / click / swipe, Esc to exit. Ctrl+P prints one slide per page. |
| `slide-01.png` … | One 1920×1080 picture per slide |
| `deck.pdf` | One page per slide; the text stays selectable |
| `deck.pptx` | 16:9 PowerPoint: each slide is a picture of everything except the text, with real text boxes on top, so the text can be edited. Speaker notes are in the notes pane. |
| `notes.md` | The speaker notes as one text |

For editing the PPTX, install the fonts the agent names (free, from Google Fonts); otherwise PowerPoint substitutes them.

## Works with

| App | How to add the skill |
|---|---|
| Claude (claude.ai, Claude Desktop) | upload the ZIP in Settings |
| Claude Code | copy the folder to `.claude/skills/` |
| OpenAI Codex | copy the folder to `.agents/skills/` |
| Google Antigravity | copy the folder to `.agents/skills/` in the workspace |

The skill is one folder, `skills/podiumforge/`, in the open Agent Skills format.

## Requirements

- Python 3.9 or newer
- `pip install -r requirements.txt`, then `python -m playwright install chromium`
- Node.js (npm), so the agent can embed fonts

Check everything with `python skills/podiumforge/scripts/check_env.py`. You can also just ask the agent to check the requirements and install what is missing.

## Install the skill (no terminal needed)

**Claude (claude.ai and Claude Desktop).** Download `podiumforge.zip` from [Releases](../../releases), open Settings → Capabilities → Skills and upload it. Your plan must include skills, and code execution must be on. You can also build the ZIP yourself: `python tools/make_zip.py` (it goes to `dist/`).

**Claude Code.** Copy `skills/podiumforge/` to `.claude/skills/` in your project or in your home folder.

**OpenAI Codex.** Copy `skills/podiumforge/` to `.agents/skills/` in your project or home folder, or ask Codex to run `$skill-installer` with the folder's GitHub URL. Restart Codex if the skill does not show up.

**Google Antigravity.** Copy `skills/podiumforge/` to `.agents/skills/` in your workspace and start a new session.

## Use it in the chat

Codex: `$podiumforge`, Antigravity: `/podiumforge`, Claude: just ask, or name the skill.

```
$podiumforge Make a presentation from this article: https://hub.neurolena.one/blog/kak-vnedrit-ii-v-biznes/
For small business owners, a 15-minute talk. Style: the attached image.
```

- **Style:** attach a reference image (a slide you like) or a JSON with colors and fonts. Without one, the default style is used: [`assets/default-style.jpg`](skills/podiumforge/assets/default-style.jpg).
- **Text:** paste your text or give a link. For a long article the agent picks what serves the goal of the talk.
- **Audience and goal:** say who will listen and what they should do afterwards; the structure follows from it.
- **About you or your company:** for a talk, a pitch or a portfolio, give the agent your name, role and facts about you. It never invents them.
- **Language:** slides come out in the language of your text. Ask if you want another one.
- **Images:** your own images, screenshots and logos come first. Otherwise the agent uses the app's built-in image generator (for example, `$imagegen` in Codex), which spends your usage limits. Diagrams and charts are drawn in code from the numbers in your text.
- **Edits:** `$podiumforge On slide 3 make the heading shorter`. The agent changes only that slide, without rereading the whole deck, and rebuilds the PDF and PPTX. It can also add or remove a slide.

## Examples

Both decks were made from a topic only (no text given), in the style of a reference image, with Google Antigravity. The agent searched the web, kept the sources in `sources.md`, and checked every number against them.

| Example | Language | Style | Files |
|---|---|---|---|
| AI agents in video editing | English | red, condensed headings | [`examples/en-red`](examples/en-red) |
| What MCP is and why AI agents need it | Russian | lime and black, bold | [`examples/ru-lime`](examples/ru-lime) |

Each folder has `deck.html`, `deck.pdf`, `deck.pptx`, `notes.md`, `sources.md` and `contact.png` (all slides on one sheet). Download `deck.html` and press **▶ Present** to try it. The facts were true at the time of the run and are not updated.

## Saving tokens

- The scripts print one short line per slide, so the agent never needs to read the heavy HTML (fonts and images are embedded in it).
- An edit goes through `slide.py`: the agent reads one slide instead of the whole file.
- Image generation spends your app's usage limits. Code-drawn pictures and charts do not.

## Limitations

- Only one format: 16:9 (1920×1080).
- The PPTX keeps the look as slide pictures; only the text is editable. Shapes, pictures and charts are part of the slide picture.
- The scripts check text, layout and readability. They cannot tell whether a picture makes sense or is drawn neatly. The agent looks at the slides for that, but give them a look yourself too.
- The text checks (numbers written as words, hedges) know only English and Russian.
- The agent does not fact-check your text. Facts and numbers are taken from it as they are.
- In claude.ai the sandbox may have no access to npm or to downloading Chromium, depending on your plan and settings.

## Disclaimer

An independent project. It is not affiliated with or endorsed by Microsoft, OpenAI, Anthropic or Google. PowerPoint is a trademark of Microsoft.

## License and credits

MIT © 2026 NeuroLena. The fonts used in the examples keep their own licenses; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## About

Made by **NeuroLena**: [neurolena.one](https://neurolena.one) · Telegram [@neurolena1](https://t.me/neurolena1) · Instagram [@neurolena1](https://instagram.com/neurolena1)

Also by NeuroLena: [swipeforge](https://github.com/neurolena1/swipeforge), Instagram carousels in the style of any reference, and [video-effects-pack](https://github.com/neurolena1/video-effects-pack), 47 video effects for vertical videos.
