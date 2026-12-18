# BRANDING.md — UDIS Brand & UI System

> **Living document** — governs every pixel, word, and animation of every UDIS UI surface. **Who
> reads it:** every agent, before creating or modifying any UI (see AGENTS.md §7 and AGENTRULES.md
> rule 13). **Who may append to it:** any agent, via the evolution protocol in §12. Changing an
> immutable value (§1.3) additionally needs a `docs/plans/` proposal + admin approval.

```text
Version: 1.0        Status: living        Owner: admin        Last updated: 2026-12-18
```

---

## 1. Brand core

### 1.1 Identity

| Field          | Value                                                                                                              |
| -------------- | ------------------------------------------------------------------------------------------------------------------ |
| Name           | `UDIS` — always uppercase in UI copy                                                                               |
| Full name      | Universal Database Intelligence System                                                                             |
| Personality    | Precise, trustworthy, quietly capable; an analyst who shows their work, never a hype bot                           |
| Tagline        | _Ask your data anything. See the evidence._                                                                        |
| Reference mood | Linear and Vercel docs meets a terminal: deep ink canvas, hairline borders, one warm accent, data-first typography |

### 1.2 Design principles

1. **Ink canvas.** Dark-first: near-black canvas, slate raised surfaces, paper text.
2. **One accent** — amber. Color = meaning (actions, focus, active state), never decoration.
3. **Evidence-led UI.** Every answer surface can expose its provenance (source, filters, snapshot,
   warnings) without leaving the screen.
4. **Type-led hierarchy.** Spacing, weight, and size do the work; boxes and lines add no decoration.
5. **Calm motion.** Fast (120–240ms), few, purposeful. No ambient loops except a live query state.
6. **Sober surfaces.** Hairline borders + surface tinting replace drop shadows.

### 1.3 Immutable brand values (change needs admin approval)

- The four primary colors (§2.1) — exact hex, exact roles.
- The font family stack (§3.1) and the type scale (§3.2).
- The no-hand-built-components rule (§6.1).
- The UDIS voice DNA (§10.1): precise, provenance always available, never a false-success claim.

---

## 2. Color system

### 2.1 Primary palette (THE four)

| Token   | Hex       | Name         | Role                                                               |
| ------- | --------- | ------------ | ------------------------------------------------------------------ |
| `ink`   | `#0C0E12` | Ink          | App canvas (dark bg), deepest layer, text on amber fills           |
| `slate` | `#14171D` | Slate        | Raised surfaces: cards, panels, sheets, inputs (dark mode)         |
| `paper` | `#F4F5F7` | Paper        | Light-mode canvas; primary text on dark surfaces                   |
| `amber` | `#E9A23B` | Signal amber | THE accent: primary actions, focus, active query state, highlights |

Contrast floor (verified WCAG, approximate): paper on ink ≈ 17.5:1 AAA; slate on paper ≈ 15.8:1 AAA;
amber on ink ≈ 8.9:1 AAA; amber on slate ≈ 8.2:1; ink on amber ≈ 8.9:1. **Banned:** white text on
amber (≈1.9:1) — always ink on amber; amber as body text on light surfaces — use `amber-deep`.

### 2.2 Application rules

- **Ratio guide ≈ 90/9/1:** neutrals take ≥90% of pixels; secondary neutrals (borders, muted text)
  ≈9%; amber ≤1% (actions, focus, one accent element per viewport).
- Dark mode is the default brand mode; light mode is a first-class sibling.
- Never use pure `#000`/`#FFF` for canvas or body text.

### 2.3 Derived neutral ramp (allowed variations)

| Token (dark)      | Hex                      | Use                                  |
| ----------------- | ------------------------ | ------------------------------------ |
| `ink`             | `#0C0E12`                | window bg, overlays                  |
| `slate`           | `#14171D`                | cards / panels                       |
| `slate-hi`        | `#1B1F27`                | hover/active surface, secondary fill |
| `slate-hi2`       | `#232833`                | pressed / deepest inset              |
| `hairline`        | `rgba(244,245,247,0.08)` | borders (1px), dividers              |
| `hairline-strong` | `rgba(244,245,247,0.16)` | emphasized borders                   |
| `ink-text`        | `#F4F5F7`                | headings, active text                |
| `ink-2`           | `#B6BAC1`                | body/secondary text                  |
| `ink-3`           | `#868B94`                | metadata, placeholders               |
| `ink-faint`       | `#565B64`                | disabled, watermark (never body)     |

Light-mode equivalents: canvas `paper #F4F5F7`, cards `#FFFFFF`, hover `#ECEEF1`, borders
`rgba(12,14,18,0.10)` / strong `rgba(12,14,18,0.20)`, primary text `#14171D`, secondary `#464B53`,
muted `#6B7078`, faint `#9AA0A8` (disabled only).

### 2.4 Accent ramp + status colors

```text
amber        #E9A23B   primary CTA, focus ring, selected, live query state
amber-hi     #F2B65C   hover on amber (dark mode)
amber-wash   E9A23B at 10–16% alpha   subtle badges, glow moods (no borders)
amber-deep   #A86F14   amber-family *text* on paper/light surfaces (≈4.6:1), links
```

Status colors exist only where the state needs them; a new hue goes through §12, never a local hex:

| State   | Dark      | Light     | Notes                                              |
| ------- | --------- | --------- | -------------------------------------------------- |
| success | `#4CC38A` | `#1F7A4D` | verified result, healthy connector                 |
| danger  | `#F15B5B` | `#C43A3A` | destructive actions, policy denial, failed query   |
| warning | `#E7B85C` | `#8F6100` | inferred relationships, truncation, stale metadata |

Always pair color with icon or text (never color alone).

### 2.5 shadcn/ui token bridge (canonical mapping)

```css
/* dark (default) */
--background: #0c0e12;
--foreground: #f4f5f7;
--card: #14171d;
--card-foreground: #f4f5f7;
--popover: #1b1f27;
--popover-foreground: #f4f5f7;
--primary: #e9a23b;
--primary-foreground: #0c0e12;
--secondary: #1b1f27;
--secondary-foreground: #f4f5f7;
--muted: #1b1f27;
--muted-foreground: #868b94;
--accent: #1b1f27;
--accent-foreground: #f4f5f7;
--destructive: #f15b5b;
--destructive-foreground: #0c0e12;
--border: rgba(244, 245, 247, 0.08);
--input: rgba(244, 245, 247, 0.12);
--ring: #e9a23b;
/* light */
--background: #f4f5f7;
--foreground: #14171d;
--card: #ffffff;
--card-foreground: #14171d;
--popover: #ffffff;
--popover-foreground: #14171d;
--primary: #e9a23b;
--primary-foreground: #0c0e12;
--secondary: #eceef1;
--secondary-foreground: #14171d;
--muted: #eceef1;
--muted-foreground: #6b7078;
--accent: #eceef1;
--accent-foreground: #14171d;
--destructive: #c43a3a;
--destructive-foreground: #f4f5f7;
--border: rgba(12, 14, 18, 0.1);
--input: rgba(12, 14, 18, 0.12);
--ring: #a86f14;
```

---

## 3. Typography

### 3.1 Family

| Use case               | Family             | Notes                                     |
| ---------------------- | ------------------ | ----------------------------------------- |
| UI + body              | **Inter**          | OFL; variable weight 100–900              |
| Mono (code, SQL, logs) | **JetBrains Mono** | OFL; SQL snippets, query plans, args-hash |

Sourcing: vendor `.woff2` files into the widget/console assets with their OFL license files.
**Local-first rule:** no runtime CDN font requests. Weights in use: 400 body, 500 labels/buttons,
700 headings. **Banned:** fake-bold, italic (except code italics), emojis as icons (use lucide).

### 3.2 The scale

| Token     | px/rem         | Weight | Tracking | Use                           |
| --------- | -------------- | ------ | -------- | ----------------------------- |
| `display` | 36 / 2.25rem   | 700    | -0.015em | onboarding hero               |
| `h1`      | 28 / 1.75rem   | 700    | -0.01em  | window titles, panel headers  |
| `h2`      | 22 / 1.375rem  | 700    | -0.005em | section headers               |
| `h3`      | 18 / 1.125rem  | 500    | 0        | card titles                   |
| `body-lg` | 16 / 1rem      | 400    | 0        | reading body, chat answers    |
| `body`    | 15 / 0.9375rem | 400    | 0        | default UI body               |
| `body-sm` | 14 / 0.875rem  | 400    | 0        | secondary fields, table cells |
| `meta`    | 12 / 0.75rem   | 500    | +0.02em  | labels, timestamps            |
| `micro`   | 11 / 0.6875rem | 500    | +0.06em  | uppercase eyebrows, chips     |

Tabular numerals in tables: `font-variant-numeric: tabular-nums`. Cap body width at ~72ch.

---

## 4. Shape, space, surface

- **Radius:** controls/inputs 8px, cards/panels 12px, modals 16px, chips full.
- **Spacing:** 4px base grid → `4 8 12 16 24 32 48 64`; dense table rows use 8/12.
- **Elevation:** borders tint > shadows. Max one soft shadow in dark mode
  (`0 8px 32px rgba(0,0,0,0.45)`) for floating layers. Light mode caps at
  `0 1px 2px rgba(0,0,0,0.06)`.
- **Hairlines:** 1px; 2px only for focus ring or a critical state stroke.

## 5. Iconography

- Single source: **lucide** (React and vanilla variants). No other icon packs, no emojis in UI copy.
- Sizes 16 (inline), 20 (default), 24 (headings); stroke width 1.75.
- Icons inherit text color; amber only when the icon itself is the action indicator.

## 6. Components — sourcing policy

### 6.1 The hard rule

**Every component is sourced, never authored.** Even a lone `Button` must mount from shadcn/ui
primitives (admin console) or from the shared Web Component primitives (widget). Custom visuals
(charts, query timeline) are compositions of existing primitives and brand assets.

### 6.2 Approved sources (in order)

| Source         | Use for                                                                                    |
| -------------- | ------------------------------------------------------------------------------------------ |
| **shadcn/ui**  | everything structural in the admin console: buttons, inputs, dialogs, sheets, tabs, tables |
| **lucide**     | icons                                                                                      |
| **Recharts**   | charts (via a shadcn chart wrapper), declarative spec only                                 |
| Web Components | the embeddable widget's primitives; tokens from §2.5 via CSS custom properties             |

### 6.3 Adaptation audit (mandatory before pasting any external component)

1. Colors → tokens (§2.3/§2.4); no pasted gradients.
2. Fonts → Inter / JetBrains Mono (§3).
3. Focus visibility + keyboard support intact.
4. Motion tokens unified (§7).
5. Demo content and dead code stripped; dependencies justified (AGENTRULES §5).

### 6.4 Conflict and missing-piece protocol

1. Missing component? Search shadcn registry → lucide → documented Web Component primitive.
2. Still nothing? **Stop. Do not hand-roll it.** Log a `docs/plans/<topic>.md` request.
3. Deviations from this file in shipped UI need a `UDIS-XXX` issue (`area: branding`) or an
   evolution-protocol edit before merge.

## 7. Motion & animation

```text
--motion-instant: 120ms;   hover, press, focus shifts
--motion-fast:    180ms;   tooltip, chips, inline reveals
--motion-base:    240ms;   panels, cards, standard transitions
--motion-slow:    400ms;   onboarding reveals
--ease-standard:  cubic-bezier(0.2, 0, 0, 1);
--ease-emphasis:  cubic-bezier(0.32, 0.72, 0, 1);
```

Ground rules: animate transform + opacity only; honor `prefers-reduced-motion`; a running query
indicator is the only loop allowed; error states switch instantly (no easing).

## 8. Logo & assets

- `UDIS` wordmark: Inter 700, tracking -0.01em. No mascot required.
- Logo assets, when created, live in `public/` and are admin-provided. Never redraw or recolor them.
- Clear space ≥ 25% of the mark's height; min size 24px inline, 16px favicon.

## 9. Accessibility bar (non-negotiable)

- WCAG 2.2 AA minimum everywhere.
- Focus indicator: 2px ring in amber (dark) / amber-deep (light), 2px offset, on every interactive.
- Hit targets ≥ 32×32 CSS px.
- Every icon-only control has `aria-label` + tooltip; decorative images `aria-hidden`.
- Keyboard-navigable without pointer; color is never the sole state signal.

## 10. Voice, copy, and the product's presence

### 10.1 Voice DNA (immutable §1.3)

- States facts first, then the caveat. Short sentences, active voice.
- Never claims success it has not verified; distinguishes zero matches from failure, denial, and
  truncation.
- Speaks with provenance available: source, timestamp, filters, warnings.
- Zero sarcasm, zero exclamation marks, no emoji.

### 10.2 UI copy rules

- Sentence case everywhere; product names keep caps.
- Buttons say the verb outcome (`Approve`, `Run query`, `Stop`) never `OK`.
- Error copy: fact + one next step. `Connection refused — check the data source host and retry.`
- Numbers/dates: user locale; never imply a limited sample is the full result.

## 11. Anti-pattern list (instant revert triggers)

- Substituting the palette (purple/blue gradients, neon chrome).
- Colored body text, multi-accent pages, glassmorphism-everywhere.
- Hand-rolled dropdowns/toggles/toasts.
- Two fonts in a view, 3+ weights on one screen.
- Animations over 500ms on state changes; decorative loading screens.
- Emojis as UI icons; lorem shipped as UI.
- Mock "success" states: a result rendered before the backend verified it (AGENTRULES rule 1).

## 12. Living-document evolution protocol

1. **Same-PR rule.** Any PR that changes a UI pattern, token, motion rule, component recipe, or
   asset MUST update this file in the same PR, bump `Version`/`Last updated`, and add a changelog
   row (§13).
2. **Uncovered case? Stop at the doc, not the code.** Edit this file (agent-editable: §2.5 mapping,
   §6 recipes, §7 details, §9 additions); admin-only values (§1.3) wait for approval.
3. **Never re-decide silently:** palette hexes, font stack, type scale, hand-built ban, voice DNA.
4. **Sync obligations:** update `docs/NAVIGATION.md` only if the doc's purpose changes; note in your
   session log that checks were run.

## 13. Changelog

| Version | Date       | Author         | Change                                                               |
| ------- | ---------- | -------------- | -------------------------------------------------------------------- |
| 1.0     | 2026-12-18 | `command-code` | Initial UDIS brand system: palette, type, shape, motion, components, |
|         |            |                | voice/copy rules, a11y bar, evolution protocol                       |
