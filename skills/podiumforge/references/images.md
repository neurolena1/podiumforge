# Step 3. Images, diagrams and charts

## Source order
1. **The user's images, screenshots and logos** first. Work on copies, do not change their meaning, do not crop faces. Blur personal data on screenshots (names, email, balances, tokens, chat lists).
2. **The app's built-in image generator**, if it exists and works without the user's keys (for example Codex `$imagegen`, Antigravity with Nano Banana). Default for illustrations and photos. Warn in the reply that generation spends usage limits.
3. **Code (SVG)** if there is no generator, it failed, or the limit ran out (say so), and always for diagrams, arrows, icons and charts.
4. **The web under a free license**, only if the user asks: record the URL and license.

## Rules
- **One illustration style per deck**, the one in the card (`illustration_style`).
- An illustration shows the slide's idea with a concrete object or action, not decoration.
- **No realistic people** unless the user gave their own photos. Hands, a silhouette from behind, objects are fine.
- No text, digits, logos or watermarks inside generated images. All text is in HTML.
- Generator prompt: object + style from the card + "no text", the same style part for every image of the deck.
- Embed images as data: URIs (long side ≤1600 px).

## Charts and diagrams (SVG in code)
- Numbers only from the source. If the source has 2 numbers, show 2 bars, not a decorative trend.
- ~80% of the chart area is data: no 3D, no shadows, no decorative gradients, no legend if the bars can be labeled directly.
- Label values on the chart; one accent color for the bar or line that carries the point, the rest neutral.
- Color is never the only carrier of meaning: add a label, an icon or a weight.
- Processes → numbered steps with arrows; comparisons → a 2–3 column table with ✓ / —.

## No generator: SVG pictures that look decent
- One object per slide, large, recognizable; simple shapes; one stroke width; card colors only.
- 8% margin inside its frame: nothing touches the edge or gets cut (`accept.py` checks clipping).
- If a slide has no good simple object, skip the picture and use a big number, a quote or a diagram instead.
- Every picture you draw must be recognizable without its caption. `accept.py` writes `icons.png` with every picture of the deck cut out large: look at each one; a crooked, broken or unclear one is redrawn simpler, replaced with a simpler object for the same idea, or generated.
- **No picture twice in a row of slides and no more than twice in the deck** unless the reference does it; a picture that only decorates (no link to the slide's idea) is allowed only when the reference uses such pictures, and then each use gets its own crop, angle or color.
