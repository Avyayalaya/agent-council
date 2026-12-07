---
title: Design and assets
layout: default
nav_order: 7
---
# Design and assets

**Working identity candidate, not final approved branding.**
This record describes the public presentation implementation. It adapts the
existing prototype rather than introducing a new visual direction.

## World and hierarchy

Cool paper, near-black ink and a yellow change signal. Flat, ruled surfaces
separate the assignment, text and findings; there are no shadows or gradients.
Yellow marks disputed material, not generic success. Status includes words and
a symbol; a check mark is not a certification.

The homepage's first viewport pairs **Keep your AI on track.** with a concrete,
fictional price-and-rollout example. Current review behavior comes next, then
limits and setup. The walkthrough holds the assignment above a document and
decision surface. At narrow widths, findings precede the document and the
prewritten draft version remains visible.

## Scope and implementation

| File | Responsibility |
|---|---|
| `index.md` | Homepage, current protocol, limits and existing install routes |
| `walkthrough.html` | Labelled fictional interactive walkthrough at `/walkthrough/` |
| `_layouts/council.html` | Shared semantic page shell, navigation, SEO and footer |
| `_includes/council-icons.html` | Decorative SVG symbols paired with visible text |
| `docs/assets/council/council.css` | Custom-layout-only presentation and responsive rules |
| `docs/assets/council/council.js` | Transient theme and prewritten example-state changes |

Only the homepage and walkthrough use the custom layout. Technical documents
retain Just the Docs styling and navigation; GitHub Markdown retains host fonts.
Links use Jekyll's `relative_url` so the project-site base path is respected.
The historical `docs/assets/ai-review-loop-v1.0.png` is unchanged.

## Tokens

| Role | Light | Dark |
|---|---|---|
| Ink | `#14202b` | `#f2f5f8` |
| Supporting text | `#526171` | `#b3bfca` |
| Ground | `#f5f7f9` | `#111a22` |
| Paper | `#ffffff` | `#192630` |
| Rule | `#d6dde4` | `#3a4b59` |
| Strong rule | `#768594` | `#8495a4` |
| Quiet surface | `#eaf0f4` | `#243440` |
| Soft change | `#fff7d5` | `#3c3418` |
| Focus | `#1558bc` | `#9fc6ff` |

The yellow change signal is `#f4cd38` with foreground `#332a04` in both modes.
Blue is reserved for keyboard focus, not a second brand accent.
The theme switch is per-page and transient: it does not save a preference.

Barlow Regular, Medium and SemiBold carry the website hierarchy, with Segoe UI
and sans-serif fallbacks. Body text is 17px (16px on narrow screens); reading
paragraphs are bounded to roughly 70-75 characters where the layout allows.
The homepage headline is fluid and capped at 5.6rem. Identifiers use system
monospace. Font loading uses `font-display: swap`.

Containers are capped at 1312px including 24px gutters (18px on narrow screens).
The main breakpoints are 1050px and 740px. Controls use a 7px radius, primary
actions are at least 46px high, icon controls are 44px, and visible focus uses a
3px outline with a 4px offset. Source tables can scroll locally if needed.
Reduced-motion preferences remove transitions.

## Reusable files

All assets below are in `docs/assets/council/`.

- [Light-background SVG mark](docs/assets/council/mark.svg) and
  [dark-background SVG mark](docs/assets/council/mark-on-dark.svg): portable
  48-by-48 viewBox alignment mark.
- PNG exports: `mark-{16,32,256,512}.png` and
  `mark-on-dark-{16,32,256,512}.png`. Use the version with sufficient background
  contrast; preserve the aspect ratio.
- [Social preview](docs/assets/council/social-preview.png): 1280 by 640, carrying
  the working identity and positioning headline. The destination page explains
  current capability. This file does not mean any repository social-preview
  settings were updated.
- Font files: `fonts/Barlow-Regular.ttf`, `fonts/Barlow-Medium.ttf` and
  `fonts/Barlow-SemiBold.ttf`. Retain the bundled
  [SIL Open Font License 1.1](docs/assets/council/fonts/OFL.txt), including the
  Barlow Project Authors attribution, when redistributing them.

Original project mark and social artwork are distributed with this repository
under its MIT licence; the font has its separate OFL terms. No private inspiration
images or reference captures are included.

## First use and maintenance

To inspect the presentation locally, use the existing Gemfile with Ruby/Bundler:
`bundle install`, then `bundle exec jekyll serve`. Open the printed server URL
with the configured `/agent-council/` base path. Start at the homepage, then open
the fictional walkthrough. Its first visible result is the original draft with
two prewritten findings; switching to the repaired example changes only this
page. No model or runtime setup is required for the website.

Preserve the visible fictional/proposed qualifications, explicit source gaps and
permission boundary when editing. Do not recast prewritten states as real
Council verdicts, a benchmark, live model progress or autonomous repair.
Do not turn the mark into an approval badge or replace the historical personal
workflow diagram with this proposed interface.

Native Jekyll rendering, keyboard interaction, viewport layout, asset loading
and product claims need separate checks. Static/browser checks are not a full
accessibility certification or runtime-quality evaluation.
