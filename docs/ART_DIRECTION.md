# Art direction — The nursery after dark

Implemented 2026-10-07 for Ryan's personal Tuck’d-In Terrors workbench.

## Design intent

Make the tool feel like a place inside the game: an abandoned nursery with a working table under lamplight. The game's tenderness, lost memories, and uncanny toys guide the atmosphere. The experiment workflow remains legible and direct.

- Environment: original moonlit nursery artwork, layered shadow, worn toys, cards, thread, a brass bell and amber lamplight.
- Palette: midnight petroleum teal, deep green, warm ivory and aged brass.
- Typography: large editorial serif headlines, italic accents, and system sans-serif controls. Fonts work offline.
- Surfaces: an ivory field-notebook form, dark green evidence panels, fine inset rules and framed library cards.
- Navigation: compact masthead and numbered sections; prominent Begin an experiment and Return to last experiment actions. The return action opens the most recently created saved experiment and focuses its result heading; it does not restart a simulation.
- Accessibility: live HTML text rather than text baked into artwork; native labeled controls, clear focus outlines, responsive layout, reduced-motion support, no parallax, no ambient audio and no animated visual effects. Decorative artwork contains no required information. Device/assistive-technology acceptance remains a roadmap item.

The image is decorative concept art, not approved printed card illustration. It is served locally and packaged with the app. All gameplay, statistics and experiment records retain the existing behavior.

## Artwork provenance

Generated with the built-in image-generation tool; no CLI fallback or external stock service used.

Final project asset: `src/tuck_in_terrors_sim/assets/nursery.png` (1536 × 1024 PNG).

Original generation retained at `/Users/ryanjohnson/.codex/generated_images/01a117af-ccaa-7301-a42b-3ad43f55fc53/exec-39c0886c-be83-4704-b4af-11f1bc173bbd.png`.

Final prompt:

> Use case: stylized-concept. Create an original premium cinematic environment for the Tuck'd-In Terrors solo card game design workbench, a haunted nursery tabletop at midnight. Wide landscape 3:2 image. On the right half: a beautifully worn small stuffed teddy bear with dark button eyes and visible stitching, a cracked antique porcelain doll partially in shadow, scattered cream playing cards with delicate abstract celestial engravings (NO readable text), a single ivory six-sided die, loose red thread and brass bell on a dark old wooden desk. Behind them a tall nursery window with misty moonlight in desaturated teal, subtly patterned peeling wallpaper, distant bed silhouette, dust in light. A warm low amber lamp glow lights the toys and tabletop from the right edge. The LEFT HALF should be mostly quiet deep midnight teal shadow and atmospheric wallpaper, with no foreground objects, to allow website title overlay. Rich tactile material detail, sophisticated handcrafted stop-motion miniature realism, editorial art direction, haunting and tender rather than violent. Restrained palette midnight petroleum teal, aged parchment, tarnished brass, warm amber. Strong depth and layered shadows, subtle film grain. Not cartoon, no neon, no red glowing eyes, no people, no lettering, no logos, no watermark. Artwork only, no interface. Save as project hero artwork.

## Verification

- Visually inspected the generated artwork and integrated page.
- Browser inspected at the existing 767px pane width, 1280px desktop width, and 390px phone width. Temporary viewport overrides were reset afterward.
- Phone home page: document width and content width both 390px; no horizontal overflow observed.
- Begin an experiment reaches the form; Return to last experiment opens and focuses the existing saved comparison.
- Themed card library and existing results rendered successfully; no browser console errors observed.
- JavaScript syntax, unique HTML IDs, literal JavaScript element references, and scoped Git whitespace checks passed.
- No engine tests or full suites were run for this visual change. Formal print and assistive-technology acceptance are not claimed.
