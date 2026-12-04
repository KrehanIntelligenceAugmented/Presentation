# Image-editing prompts (optional photorealistic upgrade)

All photographs are synthetic and rendered by `tools/make_synthetic.py` (fictitious hospital leadership retreat, no real people, institutions or content). Any re-render must keep it that way: no real names, logos, faces or workshop content. If you want an even more photorealistic version, give an image-editing model (any model with reference-image editing) the synthetic `assets/scenes/opening.jpg` as reference plus one of the prompts below. Keep the results labelled as simulated/illustrative.

## Version A — “The illusion of strategy” (opening scene)

```
Edit this photograph realistically. Keep the exact camera angle, the grey pinboard, the blue-ruled flipchart sheet at the top with its fictitious agenda ('Leadership Retreat – Hospital Strategy'), the lighting, white balance, depth of field and phone-camera grain unchanged.

Replace only the yellow moderation cards in the lower half. Remove them completely and pin a fresh sheet of plain white flipchart paper over that area, attached with two strips of beige masking tape at the top corners.

On that sheet place paper moderation cards, each fixed with a round push-pin, slightly irregular, casting soft realistic shadows:
Row 1 (small cards, scattered, slightly rotated): pink “?”, yellow “!”, blue “??”, green “!?”, violet “???”, orange “…”.
Row 2 (two cards, centred): pink “I”, yellow “think”.
Row 3 (five cards, one word each): pink “I”, blue “have”, yellow “made”, green “a”, pink “strategy.”

All text is hand-written with a dark blue/black chisel marker in natural, slightly uneven print handwriting — no digital fonts. Every word must be on its own separate card. Cards are matte paper with subtle texture and curled lower edges. Photorealistic, same room, same light. No extra objects, no people.
```

## Version B — “The emergence of strategy” (final scene)

```
Edit this photograph realistically. Keep the exact camera angle, pinboard, the blue-ruled flipchart sheet at the top with its handwriting, lighting, white balance and grain unchanged.

Replace the yellow moderation cards in the lower half with a fresh sheet of plain white flipchart paper, taped at the top corners, holding hand-written paper moderation cards fixed with push-pins and casting soft realistic shadows:
Row 1: green “Validated assumptions”, blue “Shared understanding”, yellow “Strategic choices”, pink “Clear priorities”.
Row 2: violet “Accountable owners”, orange “Measurable outcomes”, white “Next review”.
Row 3 (one word per card, uppercase): pink “WE”, blue “HAVE”, yellow “MADE”, green “A”, pink “STRATEGY.”
Row 4: one larger yellow card “TOGETHER.”

Natural marker handwriting (dark blue/black), slightly uneven; cards slightly irregular but clearly ordered — calmer and more structured than a chaotic workshop board. Photorealistic, same room, same light. No extra objects, no people.
```

## Checks after generation

- Every word is on its own card; spelling exactly as above.
- The top flipchart, board frame and lighting are unchanged.
- Replace the files `assets/scenes/opening.jpg`, `assets/scenes/final.jpg` (and re-crop `assets/scenes/opening-sentence.jpg` + update the card boxes in `index.html` → `BOXES` if the card positions change).
