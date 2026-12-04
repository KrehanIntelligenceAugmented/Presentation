# Changelog

## 2026-12-04 · Six synthetic workshop photographs (final image assets)

Only image assets and the references needed to show them were changed — no change to texts, frameworks, comments, matrix, follow-up logic, modes, typography, colours or animations.

- **Six new synthetic photographs** of one fictitious hospital leadership retreat (`assets/workshop-board-01…06.jpg` + thumbnails), rendered by `tools/make_synthetic.py`: same seminar room (wall, window, floor), moderation boards / flipcharts / kraft paper, coloured cards and sticky notes, felt-tip handwriting, pins, natural shadows, varied camera angles, out-of-focus table with cup, marker and handout in the foreground, phone-camera look (lens distortion, chromatic aberration, sensor noise, tone curve). Discreet in-image mark “Synthetisches Beispiel · Synthetic example”. Card texts exactly as specified (B01 Leadership & Accountability … B06 Strategic Alignment & Next Steps incl. “Das nehmen wir ins nächste Meeting mit” and “Next steps: Define next steps.”); deliberately without KPIs, owners, deliverables or targets. Illustrative, literature-informed phrasing — no invented studies or frequencies.
- **One gallery everywhere:** the lightbox now holds exactly these six images (previously 9 entries: opening montage, 7 boards, final montage). All photo buttons (“View workshop photograph / Workshopfoto ansehen” ×2, “Explore workshop gallery / Beispiel-Workshop ansehen” ×2), the thumbnail strip, the lightbox thumbnails and the print gallery use it. Opening and final montage stay unchanged in their chapters (and in the capture animation / master-prompt input graphic).
- Removed: the previous seven boards `assets/workshop/board-01…07.jpg` (synthetic, superseded).
- Note: rendered procedurally (no generative image model is available in this environment) — photographic in look, but a trained eye will recognise them as renderings.

## 2026-12-04 · Card workspace restored, chapter 04 made interactive, plainer German

**Why:** annotations and the “where we think we are / where we actually are” sliders were still in the code but hidden (sliders only in card 3, annotation editing only in Workshop mode) — in Pitch mode they looked lost.

- **Team workspace in every card panel (I · think · I · have · made · a · strategy.), in both modes:** ① *Standortbestimmung* — two sliders per card with gap band and plain-language gap note, button “Lücke als Aufgabe übernehmen →”; ② *Annotationen* — add / edit / delete with name and type, decision state (offen / entschieden / noch nicht möglich) + rationale; ③ *Aufgaben & Verantwortung* — Wer? / Bis wann / Was ist zu tun? / Ergebnis, status pill, link to all work packages. Everything is saved in localStorage and appears in chapter 04, the matrix, the agenda and the report.
- **Epistemic ladder removed** (too academic). THINK now has a simple **Fakten-Check**: statements from the workshop marked Vermutung / Belegt / Unklar, with Gemba hint and pre-mortem.
- **Plainer German** for hospital managers: questions, titles and “Von … zu …” lines rewritten; Lean terms kept (Gemba, PDCA, KVP, A3, Hoshin Kanri, Catchball, Soll-Ist, Shopfloor-Board). German sub-lines under the chapter headlines.
- **Chapter 04 pipeline (7 / 6 / n / n / n):** clickable stages with count-up, flowing turquoise marker, staggered entrance, live mini charts (card chips, dimension dots, annotation bars per card, revision-type dots, decision squares), bump animation when a value changes, detail view per stage with jumps into the card workspace and decision cycling.
- Mobile: maturity level names move below the sliders on narrow panels (no overlapping labels).
- Print/PDF: chapter 03 now prints a one-page overview of the six dimensions; pipeline prints with real values (no grey shadow boxes); report includes position check per card and fact check.
- Fixed: the report printed “[object Object]” for methods and “From … to …” lines; URL parameter `?mode=` now overrides a saved mode.
- Old saved states are migrated automatically (old maturity values → HAVE position).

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
