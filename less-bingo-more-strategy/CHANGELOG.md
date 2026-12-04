# Changelog

## 2026-12-04 · Opening montage restored, history cleaned, copyright

**Decision:** the first photograph of the homepage (flipchart “AI landscape – eine gemeinsame Sprache und Vorgehensweise finden”, agenda incl. “Input Ingomar”, original handwriting) stays — as the opening and final photo montage, in the app and in the repository. All other real workshop photographs are removed from the repository **including its Git history**.

- Opening scene = the original montage (real upper flipchart + composited cards *I think / I have made a strategy.*) plus the yellow sticky note *Next steps: Define next steps.*; final scene = the same montage board, transformed. Labelled “Photo montage · Illustrative example” / “Fotomontage · Illustratives Beispiel”. Seven workshop boards stay fully synthetic.
- Opening and final photo are shown in full again (no crop; the “AI landscape” heading and the original handwriting are visible).
- Copyright: discreet line in the first view (“© 2026 KREHAN | INTELLIGENCE AUGMENTED · Methodik, konzeptionelle Datenerhebung und Gestaltung” — deliberately without “all rights reserved”), small © mark in both montage images, `author`/`copyright` meta tags, notice in the appendix and README.
- Purged from the GitHub repository and its history (history of `less-bingo-more-strategy/` squashed into one commit; previous commits 8436989, 4db2ce0, 11d3726 replaced):
  - `assets/original-workshop.jpg` — unedited pinboard photo (lower part with the real yellow workshop cards)
  - `assets/originals/pinboard.jpg` (+ `-thumb`) — pinboard with moderation cards
  - `assets/originals/pain-points.jpg` (+ `-thumb`) — flipchart “Pain points”
  - `assets/originals/research-pain-points.jpg` (+ `-thumb`) — flipchart “Pain points” (research)
  - `assets/originals/measures.jpg` (+ `-thumb`) — flipchart “Maßnahmen”
  - `assets/originals/rollout.jpg` (+ `-thumb`) — flipchart “Wie ausrollen?”
  - old `krehan-intelligence-augmented-standalone.html` / `.pdf` of the first release (contained the photos above embedded)
  - `tools/make_scenes.py` (needed the unedited source photos)
  Source photos remain only with the author (IMG_4994–4998.HEIC, not in the repository).

## 2026-12-04 · Polishing release (synthetic workshop environment)

**Images**
- Real workshop photographs removed from the app (pinboard, five flipcharts). *(Opening/final montages were temporarily replaced by synthetic scenes — reverted in the entry above.)*
- New: nine fully synthetic photographs of a *fictitious* hospital leadership retreat, rendered from scratch by `tools/make_synthetic.py` — opening scene (fictitious agenda "Leadership Retreat – Hospital Strategy", 09:00–11:45), seven themed boards (B01 Leadership & Accountability … B07 Executive summary) and the final scene. Different board types (moderation boards with metal frame, grid/plain flipcharts on easels, kraft paper), layouts (grid, mind map, cluster with dot voting, table with empty "Wer?" column, strategy house), card colours, handwritings, perspectives and light.
- Humorous yellow sticky note **"Next steps: Define next steps."** in the opening scene and on B07 (next to the circled climax "Das nehmen wir ins nächste Meeting mit.").
- Card text wraps only at word boundaries and shrinks to fit — no mid-word breaks.
- Card positions for the "cards detach from the photo" animation regenerated (`BOXES`).
- Scene files moved to `assets/scenes/` (new names also prevent stale browser caches).

**Gallery**
- One shared lightbox for every photo button: ‹ › buttons, ←/→ keys while open, `n / 9` counter, thumbnail row, Esc / ✕ / backdrop click to close. No button leads to an empty view (lightbox has a valid default image).
- Chapter 01 strip shows all seven boards with bilingual titles.
- Print/PDF: new print-only gallery with all seven boards; chapter 02 flow diagram no longer clipped in print.

**Labels**
- "Originalfoto ansehen" → "Workshopfoto ansehen" · "Original-Workshopfoto ansehen" → "Beispiel-Workshop ansehen" · "Originale, unbearbeitete Flipcharts" → "Typische Workshop-Situationen".
- EN: View workshop photograph · Explore workshop gallery · Example workshop boards · simulated strategy workshop · Workshop input.
- Subtle caption on every photo: "Simulated workshop · Illustrative example" / "Synthetische Workshop-Situation · Illustratives Beispiel". Nothing synthetic is called "original" anywhere.
- "View workshop photograph" in chapter 02 is now bilingual.

**AI analysis (chapter 02)**
- The MODEL circle is now turquoise (#00e5ff, the KREHAN accent from earlier pitches) with a glowing dot that continuously orbits the circle ("the model is working").
- "Model-agnostic · illustrative mockup" in the same turquoise with an occasional light reflection sweeping across it. Both respect `prefers-reduced-motion`; print uses a static, darker turquoise.

**Robustness**
- Cause of empty images: the HTML depended on the `assets/` folder (opened alone or from another viewer → broken images), and the standalone swapped images at runtime. The standalone now embeds every image and the font **statically** as data URIs (no external files, no runtime swap, works via `file://`).

## 2026-12-04 · First release
- Interactive storytelling app, chapters 00–09, Pitch/Workshop modes, EN/DE, reflection loop, assignment matrix, agenda/ICS export, PDF.
