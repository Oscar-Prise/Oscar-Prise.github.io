# Old site theme: "Parchment & Maroon" (archived reference)

The site used this theme until the December 2026 redesign. The full source is still in
`css/style.css`, and `work.html` still uses it, so you can see it live there.
This file pulls out the parts worth reusing: colors, fonts, the red ribbon, and the small motifs.

The new pages use `css/site.css` (white, blue accent `#1f5fa8`, Inter and Source Serif 4).
To bring the old look back, see **"Applying it to site.css"** at the bottom.

---

## 1. Color palette

| Token | Hex | Used for |
|---|---|---|
| `--parchment` | `#F7F1E1` | Page background |
| `--parchment-2` | `#EFE5C7` | Cards, stat tiles, tags, cover content column |
| `--parchment-3` | `#E4D6AC` | Placeholder media slots (darker paper) |
| `--maroon` | `#7A241D` | **Main accent**: links, ribbon, eyebrows, gear icon, bullets |
| `--maroon-bright` | `#A6362A` | Hover and focus outlines, italic subheads, photo border, cover thesis lines |
| `--maroon-deep` | `#43110F` | Dark blockquote ("thesis") background |
| `--rust` | `#A8571E` | Secondary warm accent (rarely used) |
| `--rust-bright` | `#C96A2E` | Secondary warm accent, brighter |
| `--ink` | `#2B1D14` | Body text and headings (warm near-black) |
| `--ink-muted` | `#5B4A3A` | Secondary text, nav links |
| `--ink-faint` | `#6E5A47` | Captions, metadata, footer, background grain |
| `--blush` | `#E3C2B3` | Foldable "dossier" sections (parchment + 25% maroon-bright) |
| `--blush-2` | `#DBB0A1` | Foldable sections, stronger (parchment + 35% maroon-bright) |
| `--blush-border` | `#B96A57` | Border of the blush folders |
| `--line` | `rgba(122,36,29,0.30)` | Hairline dividers (maroon at 30%) |
| `--line-strong` | `rgba(122,36,29,0.58)` | Card borders, nav underline (maroon at 58%) |

The blush colors are computed so they stay in sync if the parchment changes:

```css
--blush:   color-mix(in srgb, var(--parchment) 75%, var(--maroon-bright) 25%);
--blush-2: color-mix(in srgb, var(--parchment) 65%, var(--maroon-bright) 35%);
```

Copy-paste token block:

```css
:root{
  --parchment:#F7F1E1; --parchment-2:#EFE5C7; --parchment-3:#E4D6AC;
  --maroon:#7A241D; --maroon-bright:#A6362A; --maroon-deep:#43110F;
  --rust:#A8571E; --rust-bright:#C96A2E;
  --ink:#2B1D14; --ink-muted:#5B4A3A; --ink-faint:#6E5A47;
  --blush:#E3C2B3; --blush-2:#DBB0A1; --blush-border:#B96A57;
  --line:rgba(122,36,29,0.30); --line-strong:rgba(122,36,29,0.58);
}
```

## 2. Typography

| Role | Font | Notes |
|---|---|---|
| Display (h1–h4, cover titles) | **Cinzel** 700 (fallback Trajan Pro, Georgia) | Roman-inscription capitals; h1 at `clamp(2.6rem, 6.5vw, 4.6rem)` |
| Body | **Source Serif 4** | 1.05rem, line-height 1.65, measure 66ch |
| Labels, nav, buttons, tags, stats | **JetBrains Mono** | Uppercase, small (0.68–0.85rem), letter-spacing 0.08–0.18em |

Google Fonts link:

```html
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600;700;900&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
```

The pattern: **Cinzel for headings, serif for reading, mono for every small label.**
Most of the "engineering dossier" feel comes from those uppercase mono labels.

## 3. The red ribbon (section divider)

A castellated maroon band, like a battlement or a gear rack, runs along the bottom of the hero
and of every major section. It is a 22 × 16 px SVG tile repeated across the page:
a 7 px solid strip along the bottom, plus an 11 px wide "tooth" every 22 px.

```css
.hero, section.plate:not(:last-of-type){ position:relative; }
.hero::after, section.plate:not(:last-of-type)::after{
  content:''; position:absolute; left:0; right:0; bottom:0; height:16px;
  background-image:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20width%3D%2222%22%20height%3D%2216%22%3E%3Crect%20x%3D%220%22%20y%3D%229%22%20width%3D%2222%22%20height%3D%227%22%20fill%3D%22%237A241D%22/%3E%3Crect%20x%3D%220%22%20y%3D%220%22%20width%3D%2211%22%20height%3D%2216%22%20fill%3D%22%237A241D%22/%3E%3C/svg%3E");
  background-repeat:repeat-x;
  background-size:22px 16px;
  background-position:left bottom;
}
```

The same SVG, decoded so it is easy to edit:

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="22" height="16">
  <rect x="0" y="9" width="22" height="7"  fill="#7A241D"/>  <!-- base strip -->
  <rect x="0" y="0" width="11" height="16" fill="#7A241D"/>  <!-- tooth -->
</svg>
```

To change the color, replace `%237A241D` (the URL-encoded `#7A241D`) in the data URI.

## 4. Vertical ribbon on the hardware "Mark" covers

On `work.html`, each hardware generation (Mark I, II, III) opens with a cover card. A solid
maroon ribbon runs down one side, with the part's cutout photo on it and the title in white Cinzel.
The ribbon alternates sides from one generation to the next (`.gen-cover.reverse`).

- Ribbon column: 32% of the card width, with a minimum height of `clamp(640px, 58vw, 820px)`.
- The solid band is inset 31.25% from the outer edge, which leaves a parchment margin for the photo to bleed into.
- Depth: a black-to-transparent fade on the outer edge, `linear-gradient(to right, rgba(0,0,0,.3), rgba(0,0,0,0) 22%)` laid over `var(--maroon)`.
- Title ("MARK I"): Cinzel 700, `#fff`, `text-shadow: 0 2px 12px rgba(0,0,0,.55)`.
- Subtitle: JetBrains Mono, `rgba(247,241,225,.92)` (parchment at 92%).
- Content column beside it: `--parchment-2`, with a large `--maroon-bright` thesis line and `▸` maroon bullets.

```css
.gen-cover-ribbon-col::before{
  content:''; position:absolute; top:0; bottom:0; left:31.25%; right:0;
  background:linear-gradient(to right, rgba(0,0,0,.3), rgba(0,0,0,0) 22%), var(--maroon);
}
.gen-cover.reverse .gen-cover-ribbon-col::before{
  left:0; right:31.25%;
  background:linear-gradient(to left, rgba(0,0,0,.3), rgba(0,0,0,0) 22%), var(--maroon);
}
```

## 5. Other motifs

**Paper grain.** A fixed, very faint diagonal hatch over the whole page makes it read like aged paper. Add `<div class="grain"></div>` as the first child of `<body>`.
```css
.grain{ position:fixed; inset:0; pointer-events:none; z-index:0; opacity:.045; mix-blend-mode:multiply;
  background-image:repeating-linear-gradient(135deg, var(--ink-faint) 0 1px, transparent 1px 3px); }
```

**Gear icon.** A generated SVG gear sits next to the "OSCAR LUO" brand, in the footer, and as a slowly spinning hero graphic (70 s per turn). The polygon points are generated by `gearPoints()` in `js/main.js` from `data-teeth`, `data-outer` and `data-inner`.
```css
.gear-poly{ fill:none; stroke:var(--maroon); stroke-width:2; opacity:.6; }
.gear-hub { fill:none; stroke:var(--maroon); stroke-width:1.4; opacity:.75; }
@keyframes spin{ to{ transform:rotate(360deg); } }   /* .gear.spin .gear-rotor{ animation:spin 70s linear infinite; } */
```

**Eyebrow label.** Small uppercase mono text, preceded by a short maroon rule.
```css
.eyebrow{ font-family:var(--font-mono); font-size:.78rem; letter-spacing:.16em; text-transform:uppercase;
  color:var(--maroon); display:flex; align-items:center; gap:.6rem; }
.eyebrow::before{ content:''; width:1.4rem; height:1px; background:var(--maroon); }
```

**Nav.** Parchment bar at 94% opacity with blur. Links are uppercase mono in `--ink-muted` and turn maroon with a 1 px maroon underline on hover or when active.
```css
header.site-nav{ background:rgba(247,241,225,0.94); backdrop-filter:blur(6px); border-bottom:1px solid var(--line-strong); }
.navlink:hover, .navlink.active{ color:var(--maroon); border-color:var(--maroon); }
```

**Buttons.** Square corners (no radius), a 1 px maroon border, uppercase mono text, and a transparent background.

**Tags.** Square chips: mono 0.8rem, `--parchment-2` fill, `--line-strong` border.

**Stat tiles.** Grid cells separated by 1 px maroon lines (`gap:1px` over a `--line-strong` background). Numbers are mono 1.9rem in maroon; labels are uppercase mono in `--ink-faint`.

**Thesis blockquote.** `--maroon-deep` fill, a 5 px `--maroon-bright` left border, and parchment-colored Cinzel text.

**Bullet markers.** Em dash `—` or `▸` in maroon instead of round bullets.

**Media placeholders.** Dashed `--line-strong` border over maroon diagonal stripes: `repeating-linear-gradient(135deg, rgba(122,36,29,0.055) 0 10px, transparent 10px 20px)` on `--parchment-3`.

**Focus ring.** `outline: 2px solid var(--maroon-bright); outline-offset: 3px;`

---

## Applying it to site.css

The new stylesheet is driven by variables, so most of the old look comes back by remapping its `:root`:

```css
:root{
  --bg:#F7F1E1;            /* parchment */
  --soft:#EFE5C7;          /* parchment-2 */
  --ink:#2B1D14;
  --body:#2B1D14;
  --muted:#5B4A3A;
  --line:rgba(122,36,29,0.30);
  --accent:#7A241D;        /* maroon */
  --accent-dark:#43110F;   /* maroon-deep */
  --accent-soft:#E3C2B3;   /* blush */
  --sans:"JetBrains Mono","Courier New",monospace;   /* only if you want mono labels everywhere */
  --serif:"Cinzel","Trajan Pro",Georgia,serif;
  --radius:0px;            /* the old theme used square corners */
}
```

Then:

1. Swap the Google Fonts link for the one in section 2. Use Source Serif 4 for body text, so leave `body` on a serif and use mono only for labels.
2. Add the ribbon rule from section 3 to `.hero` and `.section`.
3. Add `<div class="grain"></div>` and the grain rule if you want the paper texture.
4. The `.white` media panels and figure cards stay white. Product photos and plots usually read better on white than on parchment.
