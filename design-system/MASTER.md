# Legal Copilot — Master Design System (`design-system/MASTER.md`)

> **Product:** Legal Copilot — Arabic-first legal case-management & legal research workspace for Egyptian legal professionals.  
> **Visual Direction:** Calm, trustworthy, classy, not dry — warm limestone/ivory paper surfaces, authoritative deep judicial navy, restrained antique brass accents, and editorial Arabic Naskh typography.  
> **Methodology:** Synthesized via `ui-ux-pro-max` (*Trust & Authority*, *Accessible & Ethical*, *Minimalism & Swiss Grid*, *Legal Services* palette, *Arabic Elegant* typography) and adapted strictly for self-hosted assets and RTL-first workflows.

---

## 1. Design Principles

1. **Calm Authority, Not Cold Sterility:** Warm paper (`#F7F5EF` / `#FFFDF9`) replaces sterile hospital-grey (`#F3F6FA`), paired with deep judicial navy (`#132644`) and warm antique brass (`#8C5E14` / `#B45309`). No neon SaaS blues, purple/pink AI gradients, or decorative glassmorphism blur.
2. **Evidence-First Hierarchy:** Legal provenance, court deadlines, and review status (`lawyer-reviewed` vs. `source-matched, not lawyer-reviewed`) are visually unmistakable without shouting. Color never acts as the sole signal—pair every semantic tint with a border, icon, or explicit label.
3. **Arabic-First Legibility:** Built around `Noto Naskh Arabic` (`LegalCopilot Naskh`) with generous line height (`1.75`–`1.85`), zero negative letter-spacing on Arabic runs, and a strict **`12px` minimum font floor** so Naskh dots and diacritics never collapse.
4. **Logical & RTL-Native Geometry:** Every margin, padding, border accent, grid area, and directional icon uses CSS logical properties (`inline-start`, `inline-end`, `block-start`, `block-end`).
5. **Single Source of Truth:** All styling must consume semantic CSS custom properties from one stylesheet layer—no inline `<style>` sprawl or `!important` overrides.

---

## 2. Color System

### 2.1 Brand, Surface & Text Tokens

| Token | Hex | Contrast Reference | Usage |
|-------|-----|--------------------|-------|
| `--color-canvas` | `#F7F5EF` | Base page background | Warm parchment/limestone app canvas |
| `--color-surface` | `#FFFDF9` | Primary card & panel | Elevated paper surface for cards, modals, workspace panes |
| `--color-surface-subtle` | `#F1EDE3` | Secondary inset surface | Filter bars, quote callouts, inactive tab tracks, table headers |
| `--color-surface-hover` | `#ECE7DA` | Interactive hover wash | Hover state for ghost rows, calendar cells, conversation items |
| `--color-border` | `#DDD6C7` | Subtle structural divider | Card borders, table hairlines, section rules |
| `--color-border-strong` | `#9E9686` | `>= 3:1` on `--color-surface` | Form input borders, checkboxes, outline buttons (WCAG non-text UI) |
| `--color-ink` | `#162133` | `15.4:1` on `#FFFDF9` | Primary body copy, table data, input values |
| `--color-ink-secondary` | `#374457` | `9.5:1` on `#FFFDF9` | Subheadings, secondary labels, navigation copy |
| `--color-ink-muted` | `#556173` | `5.8:1` on `#F7F5EF` | Metadata, timestamps, helper copy, empty-state descriptions |

### 2.2 Authority & Interactive Tokens

| Token | Hex | Contrast Reference | Usage |
|-------|-----|--------------------|-------|
| `--color-navy` | `#132644` | `13.9:1` with `#FFFFFF` | Sidebar rail, primary CTA buttons, page `h1`/`h2`, table emphasis |
| `--color-navy-hover` | `#1C365E` | `11.1:1` with `#FFFFFF` | Primary button hover, sidebar hover surfaces |
| `--color-navy-soft` | `#E8EDF5` | `12.1:1` with `#132644` | Active navigation highlight, selected day fill |
| `--color-on-navy` | `#FFFFFF` | — | Text/icons on `--color-navy` |
| `--color-link` | `#1B4B91` | `8.2:1` on `#FFFDF9` | Inline links, legal authority citations, focus accents |
| `--color-brass` | `#925E12` | `5.3:1` on `#FFFDF9` | Restrained warmth: active rail bar, research composer top rule, bookmark/priority accent |
| `--color-brass-soft` | `#F5EEDC` | `5.0:1` with `#7A4D0D` | Active research conversation pill, warm selection wash, badge fill |
| `--color-focus-ring` | `#1B4B91` | `> 4.5:1` on canvas/surface | `3px solid` focus outline (`outline-offset: 2px`) across light surfaces |
| `--color-focus-ring-dark` | `#93B8F5` | `> 7:1` on `#132644` | `3px solid` focus outline inside the dark navy sidebar rail |

### 2.3 Semantic Status Tokens (Legal & Matter States)

All status combinations satisfy WCAG AA (`>= 4.5:1` text contrast) and preserve muted, dignified editorial tones:

| State | Text (`--status-*-fg`) | Background (`--status-*-bg`) | Border (`--status-*-border`) | Meaning |
|-------|------------------------|------------------------------|------------------------------|---------|
| **Verified / Done** | `#145A38` | `#EAF4EE` | `#BDDCCB` | Completed task, lawyer-signed/verified record |
| **Open / Active** | `#1A4480` | `#EBF1FA` | `#C3D4EE` | Active matter, upcoming court session, in-progress item |
| **Caution / Due Soon** | `#7C4808` | `#FAF1DE` | `#E5CFA0` | Approaching deadline, `source-matched, not lawyer-reviewed` caution |
| **Overdue / Danger** | `#9B221B` | `#FBECEB` | `#ECC2BF` | Missed deadline, overdue task, destructive action, validation error |
| **Closed / Archived** | `#4B5668` | `#EEECE6` | `#D7D3C9` | Closed matter, inactive account, neutral archive tag |

### 2.4 Dark Sidebar Rail Tokens (Default Shell Chrome)

| Token | Hex | Usage |
|-------|-----|-------|
| `--rail-bg` | `#10213B` | Deep architectural navy navigation rail |
| `--rail-border` | `#243B5E` | Internal dividers inside sidebar |
| `--rail-text` | `#DCE5F2` | Default nav label (`> 10:1` on `--rail-bg`) |
| `--rail-text-muted` | `#A7BAD4` | Group kickers & secondary tenant context (`> 5.5:1` on `--rail-bg`) |
| `--rail-hover-bg` | `#1B3256` | Nav hover fill |
| `--rail-active-bg` | `#F7F5EF` | Active nav pill (light ivory contrast island) with `#132644` text and `4px` `--color-brass` inline-start bar |

---

## 3. Typography (Self-Hosted Fonts Only)

**Hard Rule:** Do **not** load fonts from Google Fonts (`fonts.googleapis.com`), CDNs, or external hosts. All font files must be served locally from `/static/fonts/`.

### 3.1 Registered Self-Hosted Font Faces

Currently present in the repository:
- `/static/fonts/NotoNaskhArabic-VF.ttf` (`SIL Open Font License 1.1`, variable `wght` `100..900`).

```css
@font-face {
  font-family: "LegalCopilot Naskh";
  src: url("/static/fonts/NotoNaskhArabic-VF.ttf") format("truetype");
  font-style: normal;
  font-weight: 100 900;
  font-display: swap;
}
```

> **Optional Future Local Addition:** If a dedicated self-hosted UI sans-serif (e.g., `IBM Plex Sans Arabic` or `Noto Sans Arabic` `.woff2`) is later bundled into `/static/fonts/`, register it via `@font-face` under `/static/fonts/` and never via external `@import`. Until then, `"LegalCopilot Naskh"` is the single self-hosted webfont family for Arabic prose and UI.

### 3.2 Font Stacks

| Role | CSS Variable | Stack |
|------|--------------|-------|
| **Arabic Primary (UI & Legal Prose)** | `--font-ar` | `"LegalCopilot Naskh", "Geeza Pro", "Segoe UI", Tahoma, Arial, sans-serif` |
| **English / Bilingual UI** | `--font-en` | `system-ui, -apple-system, "Segoe UI", Tahoma, sans-serif` |
| **English Editorial Display** | `--font-en-display` | `Georgia, "Times New Roman", serif` |
| **Monospace (Case IDs, Codes, Logs)** | `--font-mono` | `ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace` |

### 3.3 Type Scale & Arabic Readability Rules

| Token | Size | Line Height | Weight | Letter Spacing | Usage |
|-------|------|-------------|--------|----------------|-------|
| `--text-page-title` | `clamp(1.375rem, 2vw, 1.75rem)` (`22–28px`) | `1.35` | `700` | `0` (AR) / `-0.015em` (EN) | Page `<h2>` titles |
| `--text-section-title` | `1.125rem` (`18px`) | `1.45` | `700` | `0` | Card headings, modal titles, hero headline |
| `--text-card-title` | `1rem` (`16px`) | `1.5` | `700` | `0` | List item titles, panel headers |
| `--text-body-ar` | `1.0625rem` (`17px`) | `1.75` | `400` | `0` | Primary Arabic UI & legal research body text |
| `--text-body-en` | `1rem` (`16px`) | `1.65` | `400` | `0` | Primary English UI & body text |
| `--text-ui-sm` | `0.875rem` (`14px`) | `1.6` | `500–600` | `0` | Buttons, nav links, table cells, secondary metadata |
| `--text-caption` | `0.75rem` (`12px`) | `1.5` | `600` | `0` (AR) / `0.03em` (EN) | **Strict minimum size.** Pills, timestamps, table headers, kickers |

**Typographic Guardrails:**
- **Never render text smaller than `12px` (`0.75rem`).** Sub-12px sizes (`8px`–`11px`) break Arabic diacritics and dots.
- **Never apply negative `letter-spacing` or `text-transform: uppercase` to Arabic text.** Keep `letter-spacing: 0` globally when `html[lang="ar"]`.
- **Measure limit:** Constrain long-form legal research answers and memo prose to `max-width: 68ch` (`~660–740px`) for comfortable scanning.
- **Tabular numerals:** Apply `font-variant-numeric: tabular-nums` to KPI numbers, invoice amounts, dates, and case counts.

---

## 4. Spacing, Radii, Elevation & Motion

### 4.1 Spacing Scale (`4px` / `8px` Rhythm)

| Token | Value | Typical Use |
|-------|-------|-------------|
| `--space-1` | `4px` | Tight icon-to-badge gaps, inline pill padding |
| `--space-2` | `8px` | Control internal gaps, compact vertical stack |
| `--space-3` | `12px` | Dense form grid gaps, list item vertical padding |
| `--space-4` | `16px` | Standard card padding (mobile), grid gutter, section gap |
| `--space-5` | `20px` | Standard card padding (desktop), filter bar spacing |
| `--space-6` | `24px` | Major section separation, modal padding |
| `--space-8` | `32px` | Main workspace horizontal/top padding (desktop) |
| `--space-12` | `48px` | Page bottom breathing room |

> **Density Toggle (`data-density="compact"`):** Scales `--space-4` -> `12px`, `--space-5` -> `16px`, and table cell padding from `12px 14px` to `8px 12px`, while **preserving the `44px` minimum interactive target height** and `12px` minimum font floor.

### 4.2 Radii & Elevation

| Token | Value | Usage |
|-------|-------|-------|
| `--radius-sm` | `6px` | Compact tags, inline code blocks, calendar event chips |
| `--radius-md` | `10px` | Buttons, inputs, selects, sidebar items, evidence rows |
| `--radius-lg` | `14px` | Standard cards, workspace panels, hero banner |
| `--radius-xl` | `18px` | Modals, auth card |
| `--radius-pill` | `999px` | Status pills, filter chips |
| `--shadow-sm` | `0 1px 3px rgba(19, 38, 68, 0.06)` | Resting cards, raised tabs |
| `--shadow-md` | `0 6px 18px rgba(19, 38, 68, 0.08)` | Sticky composer, hover cards, dropdown popovers |
| `--shadow-lg` | `0 20px 54px rgba(12, 25, 48, 0.20)` | Modals, toast notifications |

### 4.3 Motion & Reduced Motion

- Standard micro-transition: `160ms cubic-bezier(0.2, 0.8, 0.2, 1)` for `background-color`, `border-color`, `color`, `box-shadow` only (never animate layout width/height).
- Respect both `@media (prefers-reduced-motion: reduce)` and `:root[data-motion="reduce"]`: disable transitions, animations, and smooth scrolling immediately.

---

## 5. Layout & Responsive Breakpoints

| Breakpoint | Shell Layout | Research Workspace | Grids & Tables |
|------------|--------------|--------------------|----------------|
| **Desktop (`> 1120px`)** | Sticky `248px` inline-start `#side` + fluid `#main` (`max-width: 1440px`, centered) | 3 columns: History (`230px`) · Main (`minmax(0, 1fr)`) · Evidence (`300px`) | 4-col stats/actions, 2-col dashboard priority cards, full tables |
| **Tablet (`801px – 1120px`)** | Sticky `228px` `#side` + `#main` | 2 columns: History (`210px`) + Main (`1fr`); Evidence wraps full-width below | 2-col grids, horizontal table scroll wrapper if needed |
| **Mobile (`<= 800px`)** | Top sticky compact bar: brand + language/firm switcher + **visible account/sign-out menu** + scrollable horizontal primary nav row (`>= 44px` buttons) | Single column stack: Main (Composer + Thread) -> Evidence -> History | 1-col stacked cards; responsive table scroll (`overscroll-behavior-inline: contain`) |
| **Small Phone (`<= 480px`)** | `12px` outer padding, full-width primary action buttons | Full-width buttons, `16px` inputs (prevents iOS zoom) | 1-col grids |

---

## 6. Core Component Specifications

### 6.1 Navigation Shell (`#side` & `.workspace-topbar`)
- **Sidebar (`#side`):** Fixed `248px` width on desktop, `--rail-bg` (`#10213B`), subtle `1px solid --rail-border` on inline-end.
- **Iconography:** Unified inline SVG stroke icons (`18px`–`20px`, `stroke-width: 1.75`, `aria-hidden="true"`). **Zero emojis (`⚖`, `◷`, `⌕`) or dot pseudo-elements (`a:before`)** as structural markers.
- **Active Item:** `--rail-active-bg` (`#F7F5EF`), `--color-navy` text, `4px` `border-inline-start: 4px solid var(--color-brass)`.
- **Mobile Account Access:** Never `display: none` the user identity / sign-out control on mobile (`<= 800px`); collapse it into a compact accessible button/menu in the top mobile bar.
- **Global Search Topbar (`.workspace-topbar`):** Consistent across all pages (including Legal Research, or collapsed gracefully to a single compact command trigger—never jarring layout-shifting removal).

### 6.2 Buttons (4-Tier Hierarchy, `min-height: 44px`)

| Variant | Class | Background | Text | Border | Use |
|---------|-------|------------|------|--------|-----|
| **Primary** | `.btn-primary` / `.primary` | `--color-navy` (`#132644`) | `#FFFFFF` | `--color-navy` | 1–2 primary actions per view (Submit, Save, New Case) |
| **Secondary / Ghost** | `.btn-secondary` / `.g` | `--color-surface` (`#FFFDF9`) | `--color-navy` | `--color-border-strong` (`#9E9686`) | Secondary actions, cancel, filters |
| **Warm Tonal** | `.btn-tonal` | `--color-brass-soft` (`#F5EEDC`) | `#6B4308` | `#DFD1B1` | Quick workspace actions, inspect/pin triggers |
| **Destructive** | `.btn-danger` / `.d` | `#9B221B` | `#FFFFFF` | `#9B221B` | Delete case, disable user, irreversible actions |

### 6.3 Form Controls & Validation
- Every `<input>`, `<select>`, `<textarea>`: `min-height: 44px`, `border: 1px solid var(--color-border-strong)`, `border-radius: var(--radius-md)`, `background: var(--color-surface)`, `font-size: 1rem` (`>= 16px` on mobile).
- Focus state: `outline: 3px solid var(--color-focus-ring); outline-offset: 2px;`.
- Invalid state: `aria-invalid="true"`, `border-color: #9B221B`, inline helper error linked via `aria-describedby`, plus an accessible summary banner when multiple fields fail.

### 6.4 Cards, Hero & Stat Tiles
- **Standard Card (`.card`):** `--color-surface` (`#FFFDF9`), `1px solid var(--color-border)`, `border-radius: var(--radius-lg)` (`14px`), `--shadow-sm`, `padding: var(--space-5)`.
- **Workspace Welcome Hero (`.workspace-hero`):** Clean `--color-navy` surface with a subtle `2px` `--color-brass` top or inline-start accent border and crisp white/ivory typography—no decorative concentric pseudo-element rings.
- **KPI Stat Card (`.stat`):** `min-height: 112px`, `padding: var(--space-5)`, `3px` inline-start accent bar (`--color-border` default, `#9B221B` when overdue > 0, `#145A38` when healthy), `font-variant-numeric: tabular-nums`.

### 6.5 Status Pills & Legal-Evidence Caution Callouts
- **Status Pills (`.pill`):** `font-size: 12px`, `font-weight: 700`, `padding: 4px 10px`, `border-radius: var(--radius-pill)`, `white-space: nowrap`, `1px solid` semantic border.
- **Legal Provenance Banner (`.research-source-caution`):** Always visible (never hidden by utility rules). Uses `border-inline-start: 4px solid`:
  - `source-matched, not lawyer-reviewed` -> Warning tokens (`#FAF1DE` bg, `#7C4808` text, `#925E12` inline-start bar).
  - `lawyer-verified` (only when explicitly verified by authorized workflow) -> Verified tokens (`#EAF4EE` bg, `#145A38` text, `#145A38` inline-start bar).

### 6.6 Tables & Document Library
- Full semantic `<table>` or consistent CSS Grid table with `min-height: 44px` row targets, `--color-surface-subtle` header (`12px` bold, `--color-ink-secondary`), `14px` body cells, and `border-bottom: 1px solid var(--color-border)`.
- On `<= 800px`, wrap tables in an overflow-x container with visible scroll indication; allow cell wrapping (`white-space: normal; overflow-wrap: anywhere`) rather than clipping Arabic titles.

### 6.7 Legal Research Three-Pane Workspace
- **History Rail:** `230px`–`250px` sticky pane (`top: 16px`), search filter, collapsible/clear conversation list with `44px` clickable rows and a dedicated `40px` delete button.
- **Main Column:** Question-first composer (`border-top: 3px solid var(--color-brass)`) with clear scope tabs (`40–44px` height, `13px–14px` text) + structured answer thread (`--font-ar`, `17px`, `line-height: 1.85`, `max-width: 68ch`).
- **Evidence Rail:** `280px`–`320px` sticky pane with filter tabs, coverage bar, expandable exact passage preview (`14px` readable text, not `10px`), and visible provenance caution callouts.

---

## 7. Arabic-First RTL Rules (Mandatory Checklist)

1. **Document Direction Sync:** `html[dir="rtl"][lang="ar"]` is the default state. Language switch updates both `dir` (`rtl` / `ltr`) and `lang` (`ar` / `en`) on `<html>`, never via inline `style` hacks alone.
2. **Logical Properties Only:**
   - **Use:** `margin-inline-start`, `margin-inline-end`, `padding-inline-start`, `padding-inline-end`, `border-inline-start`, `border-inline-end`, `inset-inline-start`, `inset-inline-end`, `text-align: start`, `text-align: end`, `border-start-start-radius`.
   - **Ban:** `left`, `right`, `margin-left`, `margin-right`, `padding-left`, `padding-right`, `border-left`, `border-right`, `text-align: left`, `text-align: right`.
3. **Bidirectional (BiDi) Isolation:** Wrap LTR strings embedded inside Arabic copy (case docket numbers `2026/142`, dates `03/12/2026`, emails, URLs, statute codes, English names) in `<bdi>` or `unicode-bidi: isolate; direction: ltr;` where punctuation reordering could occur (e.g., parentheses, slashes, `+` signs).
4. **Input Alignment:** Email, password, URL, and numeric code inputs keep `dir="ltr"` with `text-align: start` (or explicit `text-align: end` in RTL only when appropriate—standard `dir="ltr"` avoids cursor jumping at `@` and `.`), while keeping their `<label>` in the document's active direction.
5. **Directional vs. Non-Directional Icons:**
   - **Mirror in RTL (`transform: scaleX(-1)` or logical SVG):** back/next arrows, pagination chevrons, sidebar collapse arrows, external-link arrows, list-indentation icons.
   - **Do NOT mirror:** scales of justice, clock/history icons, checkmarks, search magnifying glass, calendar grids (note: Egyptian week starts **Saturday** or **Sunday**—keep weekday headers aligned to `ar-EG` order from inline-start to inline-end).
6. **Grid & Flex Flow:** Rely on CSS Grid/Flexbox natural inline direction (`grid-template-areas: "history main inspector"` automatically places `history` on the right in RTL and left in LTR—do not add conflicting `:dir(ltr)` overrides that reverse semantic rail order).
7. **Arabic Line Wrapping & Shaping:** Never apply `word-break: break-all` or `letter-spacing != 0` to Arabic headings or buttons (breaks ligatures/connected letters). Use `overflow-wrap: break-word` / `anywhere` only for long filenames or URLs.
