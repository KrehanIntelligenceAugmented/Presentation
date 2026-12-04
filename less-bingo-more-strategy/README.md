# KREHAN | INTELLIGENCE AUGMENTED

**The end of bullshit bingo as we know it …**
*Less bingo. More strategy. — Augmented Intelligence for Strategists.*

An interactive, vertically scrolling storytelling experience that demonstrates a method for AI-augmented strategy work: **from collecting opinions to creating strategy**. It works as a 3–5 minute executive pitch *and* as a working prototype for real strategy retreats.

> AI is not the strategist. AI augments the strategists.

---

## Files

| Path | What it is |
|---|---|
| `index.html` | The application (HTML + CSS + vanilla JS, no frameworks, no server). |
| `krehan-intelligence-augmented-standalone.html` | Same application as **one single file** with all images and the font embedded statically as data URIs, no external files (≈ 10 MB). Works offline by double-click. |
| `krehan-intelligence-augmented.pdf` | Print/PDF version generated from the print view (workshop mode, demo data, English). |
| `assets/scenes/opening.jpg` | **Opening scene** – photo montage: the upper flipchart with the agenda “AI landscape” is the author’s own workshop photograph (kept on purpose); composited below: `?`/`!` cards, the seven cards *I think / I have made a strategy.* and the yellow sticky note *Next steps: Define next steps.* (+ `opening-small.jpg`). |
| `assets/scenes/final.jpg` | **Final scene** – the same montage board, transformed: *WE HAVE MADE A STRATEGY. TOGETHER.* (+ `final-small.jpg`). |
| `assets/scenes/opening-sentence.jpg/.json` | Detail crop of the seven sentence cards + their exact positions (used for the “cards detach from the photo” animation, mirrored in `BOXES` in `index.html`). |
| `assets/workshop-board-01…06.jpg` | Six synthetic photographs (+ `-thumb.jpg`) of **one** fictitious hospital leadership retreat — same seminar room, same materials, phone-camera look, discreet mark “Synthetisches Beispiel · Synthetic example”: B01 Leadership & Accountability · B02 Communication & Collaboration · B03 Patient Experience & Quality · B04 Operational Excellence · B05 Digital Transformation & Innovation · B06 Strategic Alignment & Next Steps (with “Das nehmen wir ins nächste Meeting mit” and the sticky note “Next steps: Define next steps.”). The card phrases are illustrative, literature-informed management phrasing (recurring themes in AHA / IHI / AHRQ material) — not quotations and not frequency data. These six images are the only gallery used everywhere in the app. |
| `assets/fonts/Kalam-Regular.ttf` | Handwriting font of the UI (SIL Open Font License, see `OFL-Kalam.txt`). |
| `tools/make_synthetic.py` | Reproducible renderer for the six synthetic boards (room with window and out-of-focus table, boards, flipcharts, paper, cards, sticky notes, pins, handwriting, perspective, light, lens distortion, chromatic aberration, sensor noise). Deterministic seeds. |
| `tools/finish_montages.py`, `tools/montage-src/` | Adds the sticky note and the discreet © mark to the two montages and writes the scene files + sentence crop. |
| `tools/fonts/` | Handwriting fonts used by the renderer (Google Fonts, SIL OFL / Apache 2.0). |
| `tools/build_standalone.py` | Builds the single-file version. |
| `methodology.md` | Sources, frameworks and what each one is used for. |
| `image-editing-prompts.md` | Prompts for an optional re-render with an image model (same fictitious content). |
| `CHANGELOG.md` | Change history. |

## Using it

Open `index.html` in a current browser (or the live GitHub Pages URL). Everything runs locally.

**Two modes (top right) — same data, same components**

- **Pitch** – guided dramaturgy, big headlines, photographs, animated transformations. Reflection detail stays collapsed until asked for.
- **Workshop** – full reflection questions, editable master prompt, annotations, human decisions, assignment matrix, meeting preparation, exports.

**Language** – EN/DE switch for explanatory text and reflection questions. Headlines and branding stay English by design.

**Keyboard** – `→` / `←` next / previous chapter · `M` switch mode · `L` switch language · `Esc` close overlays. All controls are reachable with `Tab`. `prefers-reduced-motion` is respected (animations jump to their end state).

URL parameters: `?mode=workshop` and `?lang=de` open the page directly in that state.

## The ten chapters

| # | Chapter | What happens |
|---|---|---|
| 00 | The illusion of strategy | Synthetic pinboard with `?`, `!`, `??`, `!?`, `???`, `…` and seven separate cards: **I think / I have made a strategy.** |
| 01 | Capture reality | Animated smartphone capture; the photo becomes the input. Gallery of six synthetic example workshop boards (shared lightbox with ‹ › navigation, `n / 6` counter, arrow keys, Esc). |
| 02 | Create the master prompt | Photo + prompt → any frontier model (model-agnostic mockup) → reflection document. Prompt: copy, edit, reset, expand. |
| 03 | Deconstruct the obvious | The seven cards lift off the photograph and become six clickable reflection dimensions (both “I” cards → one dimension): I · THINK · HAVE · MADE→MAKE · A · STRATEGY — with stakeholder network, fact check (assumption / backed by data / unclear, Gemba hint, pre-mortem), maturity scale, Choice Cascade (company / public institution / hospital; opens on hospital), clickable PDCA, coherence architecture (Hoshin Kanri), classification aid, strategy kernel and vocabulary check. **Every card panel contains the team workspace:** ① position check with two sliders “where we think we are / where we actually are” and the gap (gap → task), ② annotations (add / edit / delete, type, name; decision state + rationale), ③ tasks & ownership (who, by when, what, result; status pill). Plain German wording for hospital managers, Lean terms kept (Gemba, PDCA, KVP, A3, Hoshin Kanri, Catchball, Soll-Ist). |
| 04 | The human reflection loop | Interactive pipeline *7 cards → 6 dimensions → annotations → sharpened understanding → decisions*: animated count-up, flowing marker, live mini visualisations; each stage is clickable and opens a detail view (annotations per card, revision types, decision status cycling with think/actual bar per card); rows jump into the card's workspace. Below: annotations and decisions per card (both modes). |
| 05 | Assign ownership | Editable assignment matrix with owner, task, deliverable, deadline, Definition of Done, dependencies, status, open questions, decisions required. Readiness = Owner + Deliverable + Deadline + DoD. |
| 06 | The next meeting | Date/time/location, auto-generated agenda from the work packages, download as `.md` / `.txt`, calendar file `.ics`; learning cycle Capture → Deconstruct → Reflect → Decide → Assign → Review → Adapt. |
| 07 | The change of pace | Traditional vs. intelligence-augmented meeting; proposed evaluation dimensions (explicitly *not* demonstrated effects). |
| 08 | The final scene | Same pinboard, transformed; animated I → WE: **WE HAVE MADE A STRATEGY. / TOGETHER.** |
| 09 | The signature | Less bingo. More strategy. |

## Data, storage, collaboration

- Annotations, decisions, tasks, meeting data, position values (think / actual per card), fact-check statements, the strategy kernel and an edited prompt are saved in **localStorage** of the current browser and survive a reload.
- **Export JSON / Import JSON** (menu, chapter 04, appendix) moves the working state between devices or people.
- **Reset demo data** restores the illustrative demo content.
- **Print / PDF** opens the print view: chapters + a complete documentation section with all decisions, annotations, work packages, owners, position check per card, fact check, kernel and the agenda; chapter 03 prints a one-page overview of the six dimensions (position bar, annotations, tasks, decision).

## Technical limitations (honest list)

- **No simultaneous multi-user collaboration.** A static HTML page has no shared backend; use JSON export/import or the PDF.
- **No live AI connection.** The AI analysis step is a clearly labelled mockup. The prompt is copied manually into a model your organisation has approved.
- **Images:** the six workshop boards are fully synthetic (procedurally rendered, labelled “Simulated workshop · Illustrative example”; no real institution, logo, person or workshop content). The opening and final scenes are photo montages on top of the author’s own flipchart photograph (labelled “Photo montage · Illustrative example”).
- localStorage can be unavailable (private mode, blocked storage). The app then shows a hint and still works; use JSON export to keep results.
- The `.ics` export uses local time without a time zone (floating time).
- All names, comments and tasks at first load are **demo data** and are marked as such.
- The maturity scale is an illustrative reflection aid, not a validated assessment. The overall method is a conceptual synthesis, not scientifically validated.

## Privacy

No analytics, no external requests, no fonts or scripts from CDNs. Nothing typed into the page leaves the browser. Do not paste confidential workshop content into external AI services without explicit approval.

## Implemented functions (checklist)

- [x] Vertical storytelling, 10 chapters, smooth scrolling, clickable next arrows, chapter rail, chapter overview menu, progress indicator
- [x] Scroll-triggered animations, reduced-motion support, keyboard navigation, focus styles
- [x] Opening and final photo montage in their chapters; six synthetic board photographs in one shared gallery/lightbox (used by every photo button and the thumbnail strip) with prev/next, counter, keyboard, close; all clearly labelled as simulated
- [x] Seven separate cards; six clickable dimensions; cards animate from the photo into digital objects
- [x] MADE → MAKE transformation; I → WE transformation; I → WE in the stakeholder network
- [x] Interactive PDCA cycle; Strategy Choice Cascade with three contexts; coherence architecture; position check (think / actual) in every card panel; fact check; classification aid; strategy kernel editor; vocabulary check
- [x] Master prompt: expandable, editable, copy (Clipboard API + fallback), reset, saved locally
- [x] Annotations: add, edit, delete, author name, seven annotation types, demo data marked
- [x] Human decision per dimension incl. “not yet possible”
- [x] Editable assignment matrix, add/delete work packages, status, readiness logic and missing-field overview
- [x] Auto-generated agenda, `.md` / `.txt` download, `.ics` download
- [x] JSON export/import, reset demo data, localStorage persistence
- [x] Presentation / Workshop mode, EN/DE switch
- [x] Print-optimised view and generated PDF
- [x] Responsive (tested at 375 px and 1400 px)

## Tests performed

Run in a Chromium-based browser pane (desktop 1400×880 and mobile 375×812):

- All chapters render, no console errors; next arrows and keyboard navigation move between chapters.
- Capture animation runs and replays; every photo button and thumbnail opens the same 6-image gallery; prev/next/arrow keys/Esc verified; every `<img>` has `naturalWidth > 0` (server version and standalone).
- Card detachment animation; each of the six dimensions opens; PDCA segments, cascade tabs, fact check (add / cycle status / delete), position sliders with gap text and gap → task, coherence toggle, classifier, glossary respond; annotation and task added inside a card panel appear in chapter 04 and in the matrix; chapter 04 stages count up, open their detail view and cycle decisions (Pitch and Workshop mode, DE and EN).
- Annotation added → edited → persisted across reload → deleted; decision state changed.
- Work package edited (deadline) → readiness switches to “Next phase prepared”; work package added; reset restores demo data.
- JSON export produced valid JSON; modified JSON imported and reflected in matrix and handover.
- Agenda generated in the required order (Anna, Paul, Julia, Michael, Sarah, Thomas); `.md` and `.ics` content verified.
- Mobile layout checked (no horizontal overflow after fix).
- PDF generated with headless Chrome from the print view and inspected.

Not tested: Safari/Firefox/iOS devices, screen readers end-to-end, very long real-world data sets, printing from mobile browsers.

## Rebuilding the images and the standalone file

```bash
python3 tools/make_synthetic.py          # the six boards; or e.g. `1 6`
python3 tools/build_standalone.py         # single file, every asset embedded as data: URI
```
If the opening scene changes, copy the boxes printed by the renderer (also in `assets/scenes/opening-sentence.json`) into `BOXES` in `index.html`.

## Copyright

© 2026 KREHAN | INTELLIGENCE AUGMENTED · Methodology, conceptual data collection and design (Methodik, konzeptionelle Datenerhebung und Gestaltung). Fonts in `assets/fonts` and `tools/fonts` keep their own open licenses.

---
© KREHAN | INTELLIGENCE AUGMENTED · *Where human judgement meets frontier intelligence.*
