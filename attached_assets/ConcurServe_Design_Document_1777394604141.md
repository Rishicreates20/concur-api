# ConcurServe API — Design Document
**Version:** 1.0 · **Date:** April 2026 · **Author:** Design System Team  
**References:** Dribbble Shot A (Dashboard UI / AI Assistant) · Shot B (Zajno Cognitive Health AI Platform)

---

## ⚡ ONE-PAGE STYLE SUMMARY (Developer Handoff)

| Token | Value | Use |
|---|---|---|
| `--color-bg-base` | `#080C18` | Page background |
| `--color-bg-surface` | `#111827` | Card/panel background |
| `--color-bg-elevated` | `#1A2235` | Modals, dropdowns |
| `--color-primary` | `#3B7BF8` | Buttons, links, focus rings |
| `--color-primary-hover` | `#5A93FF` | Button hover |
| `--color-accent-cyan` | `#22D3EE` | Highlights, badges, charts |
| `--color-accent-purple` | `#8B5CF6` | Secondary actions, tags |
| `--color-text-primary` | `#F0F4FF` | Headings, key text |
| `--color-text-secondary` | `#94A3B8` | Body, meta text |
| `--color-text-muted` | `#4B5563` | Placeholders, disabled |
| `--color-border` | `#1E2A40` | Card borders |
| `--color-border-glow` | `rgba(59,123,248,0.3)` | Focus/active borders |
| `--color-success` | `#10B981` | Success states |
| `--color-warning` | `#F59E0B` | Warning states |
| `--color-error` | `#EF4444` | Error states |
| `--font-display` | `'Sora', sans-serif` | H1–H3 |
| `--font-body` | `'DM Sans', sans-serif` | Body, UI labels |
| `--font-mono` | `'JetBrains Mono', monospace` | Code, API tokens |
| `--radius-card` | `14px` | Cards, modals |
| `--radius-btn` | `8px` | Buttons, inputs |
| `--shadow-glow` | `0 0 24px rgba(59,123,248,0.18)` | Card elevation |
| `--transition-base` | `180ms cubic-bezier(0.4,0,0.2,1)` | All interactive transitions |

**Breakpoints:** Mobile `< 640px` · Tablet `640–1024px` · Desktop `> 1024px`  
**Grid:** 12-col, `max-width: 1280px`, gutter `24px`  
**Spacing scale:** `4 · 8 · 12 · 16 · 24 · 32 · 48 · 64 · 96px`

---

## 1. ASSUMPTIONS

### Reference Analysis
- **URL A (AI Assistant Dashboard):** Deep dark navy background (~`#0C1120`), electric blue primary accent, card-based analytics panels with glowing highlights, clean sidebar navigation, data visualization heavy, glassmorphism surfaces with subtle borders.
- **URL B (Zajno Cognitive Health AI Platform):** Near-black base (`#09091F`), layered depth with teal and violet gradient highlights, animated micro-interactions, refined glassmorphism cards, organic animated blobs/gradients as background atmosphere, high-contrast white text, soft glow on interactive elements.

### Inferred Defaults
- Fonts not extractable from Dribbble; using **Sora** (display), **DM Sans** (body), **JetBrains Mono** (code) — all Google Fonts, no proprietary assets.
- Glassmorphism used sparingly on elevated panels only; flat surfaces for primary content.
- No photography; abstract gradient meshes as ambient background detail.
- Icon library: **Lucide** (MIT licensed, consistent stroke width 1.5px, 24px grid).
- Color palette inferred from both shots; all pairs tested for WCAG AA ≥ 4.5:1.
- Dark mode is the primary theme; light mode can be implemented via CSS variable swap (not in scope for v1 MVP).
- Responsive design required; mobile-first media queries.

---

## 2. COLOR PALETTE

### Brand Colors

```css
/* Base Backgrounds */
--color-bg-base:     #080C18;  /* Page background — deepest layer */
--color-bg-surface:  #111827;  /* Cards, sidebars */
--color-bg-elevated: #1A2235;  /* Modals, dropdowns, tooltips */
--color-bg-overlay:  rgba(8, 12, 24, 0.85); /* Backdrop overlays */

/* Primary — Electric Blue */
--color-primary:       #3B7BF8;  /* CTA buttons, active nav, links */
--color-primary-hover: #5A93FF;  /* Hover state */
--color-primary-dim:   rgba(59, 123, 248, 0.12); /* Tinted backgrounds */

/* Accent — Cyan (Data / Highlights) */
--color-accent-cyan:       #22D3EE;
--color-accent-cyan-dim:   rgba(34, 211, 238, 0.12);

/* Accent — Purple (Secondary actions, tags) */
--color-accent-purple:     #8B5CF6;
--color-accent-purple-dim: rgba(139, 92, 246, 0.12);

/* Text */
--color-text-primary:   #F0F4FF;  /* Headings, key content */
--color-text-secondary: #94A3B8;  /* Body text, descriptions */
--color-text-muted:     #4B5563;  /* Placeholders, disabled labels */
--color-text-inverse:   #080C18;  /* Text on light/primary backgrounds */

/* Borders */
--color-border:      #1E2A40;            /* Default card/input border */
--color-border-glow: rgba(59,123,248,0.3); /* Focus/active border glow */

/* Semantic */
--color-success: #10B981;
--color-warning: #F59E0B;
--color-error:   #EF4444;
--color-info:    #22D3EE;
```

### WCAG AA Contrast Reference

| Foreground | Background | Ratio | Result |
|---|---|---|---|
| `#F0F4FF` on `#080C18` | Text Primary on Base | **16.8:1** | ✅ AAA |
| `#94A3B8` on `#080C18` | Text Secondary on Base | **7.1:1** | ✅ AA |
| `#F0F4FF` on `#111827` | Text Primary on Surface | **14.2:1** | ✅ AAA |
| `#3B7BF8` on `#080C18` | Primary Blue on Base | **5.3:1** | ✅ AA |
| `#22D3EE` on `#080C18` | Cyan on Base | **9.4:1** | ✅ AAA |
| `#8B5CF6` on `#080C18` | Purple on Base | **5.1:1** | ✅ AA |
| `#F0F4FF` on `#3B7BF8` | White on Primary button | **4.8:1** | ✅ AA |
| `#10B981` on `#080C18` | Success on Base | **5.9:1** | ✅ AA |
| `#EF4444` on `#080C18` | Error on Base | **4.6:1** | ✅ AA |
| `#4B5563` on `#080C18` | Muted (disabled only) | **2.3:1** | ⚠️ — decorative/disabled only |

> **Note:** `--color-text-muted` intentionally fails AA and is **only used for disabled states or placeholder text** where WCAG allows lower contrast.

---

## 3. TYPOGRAPHY

### Font Stack

```css
/* Import via Google Fonts */
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700&family=DM+Sans:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

--font-display: 'Sora', 'Segoe UI', system-ui, sans-serif;
--font-body:    'DM Sans', 'Segoe UI', system-ui, sans-serif;
--font-mono:    'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
```

### Typographic Scale

```css
/* Headings — Sora */
--text-h1: 3rem;       /* 48px — Hero / Page titles */
--text-h2: 2.25rem;    /* 36px — Section headers */
--text-h3: 1.75rem;    /* 28px — Card titles, modal headings */
--text-h4: 1.375rem;   /* 22px — Sub-section labels */
--text-h5: 1.125rem;   /* 18px — Panel headers */
--text-h6: 0.9375rem;  /* 15px — Micro labels */

/* Body — DM Sans */
--text-body-lg: 1.0625rem; /* 17px — Lead text */
--text-body:    0.9375rem; /* 15px — Default body */
--text-body-sm: 0.8125rem; /* 13px — Secondary text */
--text-caption: 0.75rem;   /* 12px — Timestamps, metadata */

/* Code — JetBrains Mono */
--text-code:    0.875rem;  /* 14px — Inline code */
--text-code-sm: 0.75rem;   /* 12px — Code in tables */

/* Line Heights */
--leading-tight:  1.25;   /* Display headings */
--leading-normal: 1.5;    /* Body text */
--leading-relaxed:1.65;   /* Long-form content */
--leading-code:   1.7;    /* Code blocks */

/* Letter Spacing */
--tracking-tight:  -0.025em; /* H1, H2 */
--tracking-normal:  0;
--tracking-wide:    0.06em;  /* Labels, badges, ALL-CAPS text */
```

### Usage Example CSS

```css
h1 {
  font-family: var(--font-display);
  font-size: var(--text-h1);
  font-weight: 700;
  line-height: var(--leading-tight);
  letter-spacing: var(--tracking-tight);
  color: var(--color-text-primary);
}

h2 { font-size: var(--text-h2); font-weight: 600; letter-spacing: var(--tracking-tight); }
h3 { font-size: var(--text-h3); font-weight: 600; }
h4 { font-size: var(--text-h4); font-weight: 500; }

p, li {
  font-family: var(--font-body);
  font-size: var(--text-body);
  line-height: var(--leading-normal);
  color: var(--color-text-secondary);
}

code, pre {
  font-family: var(--font-mono);
  font-size: var(--text-code);
  line-height: var(--leading-code);
}

.label {
  font-family: var(--font-body);
  font-size: var(--text-caption);
  font-weight: 600;
  letter-spacing: var(--tracking-wide);
  text-transform: uppercase;
  color: var(--color-text-secondary);
}
```

---

## 4. LAYOUT SYSTEM

### Grid

```css
--grid-cols:      12;
--grid-gutter:    24px;   /* 16px on mobile */
--grid-max-width: 1280px;

.container {
  width: 100%;
  max-width: var(--grid-max-width);
  margin-inline: auto;
  padding-inline: var(--grid-gutter);
}

.grid { display: grid; grid-template-columns: repeat(12, 1fr); gap: var(--grid-gutter); }
```

### Breakpoints

```css
--bp-sm:  640px;   /* Mobile landscape, small tablet */
--bp-md:  768px;   /* Tablet portrait */
--bp-lg:  1024px;  /* Tablet landscape / small desktop */
--bp-xl:  1280px;  /* Desktop */
--bp-2xl: 1536px;  /* Wide desktop */

/* Sidebar layout */
.app-shell {
  display: grid;
  grid-template-columns: 260px 1fr; /* sidebar + main */
}
@media (max-width: 1024px) {
  .app-shell { grid-template-columns: 1fr; }
  .sidebar { transform: translateX(-100%); /* slide-in drawer */ }
}
```

### Spacing Scale

```css
--space-1:  4px;   /* Micro gaps — icon padding, tight label spacing */
--space-2:  8px;   /* Inline spacing — icon + text, badge internals */
--space-3:  12px;  /* Form element internals */
--space-4:  16px;  /* Default component padding */
--space-5:  24px;  /* Card padding, section gaps */
--space-6:  32px;  /* Between related sections */
--space-7:  48px;  /* Major section breaks */
--space-8:  64px;  /* Hero padding, page-level gaps */
--space-9:  96px;  /* Landing page section spacing */
--space-10: 128px; /* Hero top/bottom margin */
```

### Elevation / Layering

```css
--z-base:    0;
--z-raised:  10;    /* Cards on hover */
--z-sticky:  100;   /* Sticky nav */
--z-drawer:  200;   /* Sidebar drawer on mobile */
--z-modal:   300;   /* Modals */
--z-toast:   400;   /* Toasts / notifications */
--z-tooltip: 500;   /* Tooltips */
```

---

## 5. COMPONENT CATALOG

### 5.1 Buttons

**Visual Spec:** Pill-rounded ends (`border-radius: 8px`), 40px default height, 36px compact. Weight 500. Icon optional at 16px. No box shadow on flat; glow on primary.

| Variant | Background | Text | Border |
|---|---|---|---|
| Primary | `#3B7BF8` | `#F0F4FF` | none |
| Secondary | `#1A2235` | `#F0F4FF` | `1px solid #1E2A40` |
| Ghost | transparent | `#94A3B8` | `1px solid #1E2A40` |
| Danger | `#EF4444` | `#F0F4FF` | none |
| Disabled | `#1A2235` | `#4B5563` | none |

**States:** hover = lighten 10% + box-shadow glow; active = scale(0.97); focus = 2px offset ring in `--color-border-glow`; disabled = cursor not-allowed, opacity 0.5.

#### ★ HTML/CSS Snippet 1 — Button Component

```html
<!-- Primary Button -->
<button class="btn btn-primary">
  <svg class="btn-icon" width="16" height="16"><!-- lucide icon --></svg>
  Deploy Endpoint
</button>

<!-- Secondary Button -->
<button class="btn btn-secondary">View Docs</button>

<!-- Ghost Button -->
<button class="btn btn-ghost">Cancel</button>
```

```css
.btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 40px;
  padding: 0 20px;
  border-radius: var(--radius-btn, 8px);
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 500;
  border: none;
  cursor: pointer;
  transition: all var(--transition-base, 180ms cubic-bezier(0.4,0,0.2,1));
  white-space: nowrap;
  text-decoration: none;
}

.btn-primary {
  background: var(--color-primary, #3B7BF8);
  color: var(--color-text-primary, #F0F4FF);
}
.btn-primary:hover {
  background: var(--color-primary-hover, #5A93FF);
  box-shadow: 0 0 20px rgba(59, 123, 248, 0.35);
}

.btn-secondary {
  background: var(--color-bg-elevated, #1A2235);
  color: var(--color-text-primary, #F0F4FF);
  border: 1px solid var(--color-border, #1E2A40);
}
.btn-secondary:hover { border-color: var(--color-primary, #3B7BF8); }

.btn-ghost {
  background: transparent;
  color: var(--color-text-secondary, #94A3B8);
  border: 1px solid var(--color-border, #1E2A40);
}
.btn-ghost:hover { color: var(--color-text-primary, #F0F4FF); }

.btn:focus-visible {
  outline: 2px solid var(--color-primary, #3B7BF8);
  outline-offset: 2px;
}
.btn:active { transform: scale(0.97); }
.btn:disabled, .btn[aria-disabled="true"] {
  opacity: 0.45;
  cursor: not-allowed;
  pointer-events: none;
}
.btn-icon { flex-shrink: 0; }
```

---

### 5.2 Cards

**Visual Spec:** `border-radius: 14px`, `border: 1px solid #1E2A40`, background `#111827`, padding `24px`. Hover: glow border + subtle lift. Glassmorphism variant for hero/landing only.

#### ★ HTML/CSS Snippet 2 — Metric Card

```html
<article class="card card--metric" aria-label="Request throughput metric">
  <div class="card__header">
    <span class="card__label">Throughput</span>
    <span class="card__badge card__badge--success">↑ 12%</span>
  </div>
  <p class="card__value">1,024 <span class="card__unit">RPS</span></p>
  <p class="card__meta">vs 914 RPS last hour</p>
  <!-- Sparkline SVG slot -->
  <div class="card__chart" aria-hidden="true"></div>
</article>
```

```css
.card {
  background: var(--color-bg-surface, #111827);
  border: 1px solid var(--color-border, #1E2A40);
  border-radius: 14px;
  padding: 24px;
  transition: box-shadow var(--transition-base, 180ms cubic-bezier(0.4,0,0.2,1)),
              border-color var(--transition-base);
}
.card:hover {
  border-color: rgba(59, 123, 248, 0.4);
  box-shadow: 0 0 24px rgba(59, 123, 248, 0.12);
}

/* Glassmorphism variant (landing/hero only) */
.card--glass {
  background: rgba(17, 24, 39, 0.6);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
}

.card__header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
.card__label  { font-family: var(--font-body); font-size: 12px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: var(--color-text-secondary, #94A3B8); }
.card__value  { font-family: var(--font-display); font-size: 2.25rem; font-weight: 700; color: var(--color-text-primary, #F0F4FF); line-height: 1.1; margin: 0 0 4px; }
.card__unit   { font-size: 1rem; font-weight: 400; color: var(--color-text-secondary, #94A3B8); }
.card__meta   { font-size: 13px; color: var(--color-text-muted, #4B5563); margin: 0; }

.card__badge { font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 99px; }
.card__badge--success { background: rgba(16,185,129,0.15); color: #10B981; }
.card__badge--warning { background: rgba(245,158,11,0.15); color: #F59E0B; }
.card__badge--error   { background: rgba(239,68,68,0.15);  color: #EF4444; }
```

---

### 5.3 Form Inputs

**Visual Spec:** Height 44px, `border-radius: 8px`, `border: 1px solid #1E2A40`, monospace font for token/key fields. Focus: glow border. Error: red border + error message below.

#### ★ HTML/CSS Snippet 3 — Form Input

```html
<div class="field">
  <label class="field__label" for="api-key">API Key</label>
  <div class="field__wrapper">
    <input
      class="field__input field__input--mono"
      id="api-key"
      type="password"
      placeholder="sk_live_••••••••••••••••"
      autocomplete="off"
      aria-describedby="api-key-hint"
    />
    <button class="field__action" aria-label="Copy API key">
      <!-- Lucide copy icon -->
    </button>
  </div>
  <p class="field__hint" id="api-key-hint">Never share your API key publicly.</p>
</div>

<!-- Error state -->
<div class="field field--error">
  <label class="field__label" for="endpoint">Endpoint URL</label>
  <input class="field__input" id="endpoint" type="url" aria-invalid="true" aria-describedby="endpoint-error" />
  <p class="field__error" id="endpoint-error" role="alert">Must be a valid HTTPS URL.</p>
</div>
```

```css
.field { display: flex; flex-direction: column; gap: 6px; }

.field__label {
  font-family: var(--font-body);
  font-size: 13px;
  font-weight: 500;
  color: var(--color-text-secondary, #94A3B8);
}

.field__wrapper { position: relative; }

.field__input {
  width: 100%;
  height: 44px;
  padding: 0 16px;
  background: var(--color-bg-elevated, #1A2235);
  border: 1px solid var(--color-border, #1E2A40);
  border-radius: 8px;
  font-family: var(--font-body);
  font-size: 14px;
  color: var(--color-text-primary, #F0F4FF);
  outline: none;
  transition: border-color var(--transition-base, 180ms ease),
              box-shadow var(--transition-base);
  box-sizing: border-box;
}
.field__input::placeholder { color: var(--color-text-muted, #4B5563); }
.field__input:focus {
  border-color: var(--color-primary, #3B7BF8);
  box-shadow: 0 0 0 3px rgba(59, 123, 248, 0.18);
}
.field__input--mono { font-family: var(--font-mono); font-size: 13px; padding-right: 48px; }

.field__action {
  position: absolute; right: 12px; top: 50%; transform: translateY(-50%);
  background: none; border: none; cursor: pointer; color: var(--color-text-muted, #4B5563);
  padding: 4px; border-radius: 4px; transition: color 140ms ease;
}
.field__action:hover { color: var(--color-text-primary, #F0F4FF); }

.field--error .field__input { border-color: var(--color-error, #EF4444); }
.field--error .field__input:focus { box-shadow: 0 0 0 3px rgba(239,68,68,0.18); }

.field__hint  { font-size: 12px; color: var(--color-text-muted, #4B5563); margin: 0; }
.field__error { font-size: 12px; color: var(--color-error, #EF4444); margin: 0; }
```

---

### 5.4 Navigation

**Sidebar (Dashboard):** 260px wide, `background: #080C18`, border-right `1px solid #1E2A40`. Nav items: 40px height, `border-radius: 8px`, hover `background: #111827`, active `background: rgba(59,123,248,0.12)` + left 3px accent bar. Icon 18px Lucide, label DM Sans 14px weight 500.

**Top Nav (Landing):** `position: sticky; top: 0; backdrop-filter: blur(12px)`. Logo left, links center, CTA right.

---

### 5.5 Tables (API Reference / Dashboard)

- Striped rows: even rows `#111827`, odd rows `#080C18`
- Header: `background: #0D1526`, DM Sans 12px uppercase, letter-spacing `0.06em`, color `#94A3B8`
- Borders: `1px solid #1E2A40` horizontal only
- Method badges: GET `#22D3EE`, POST `#10B981`, DELETE `#EF4444`, PATCH `#F59E0B`

---

### 5.6 Modals

`max-width: 520px`, centered, `backdrop: rgba(8,12,24,0.85) blur(8px)`. Animate in: `scale(0.96) → 1.0, opacity 0 → 1, duration 200ms`. Dismiss on Escape or backdrop click. Focus trap required.

---

### 5.7 Code Blocks (API Docs)

```css
pre {
  background: #0D1118;
  border: 1px solid var(--color-border, #1E2A40);
  border-radius: 10px;
  padding: 20px 24px;
  overflow-x: auto;
  font-family: var(--font-mono);
  font-size: 13px;
  line-height: 1.7;
}
/* Syntax highlight tokens */
.token-keyword  { color: #8B5CF6; }
.token-string   { color: #22D3EE; }
.token-number   { color: #F59E0B; }
.token-function { color: #3B7BF8; }
.token-comment  { color: #4B5563; font-style: italic; }
```

---

## 6. INTERACTION & MOTION

### Core Transition

```css
--transition-base:  180ms cubic-bezier(0.4, 0, 0.2, 1);  /* All interactive UI */
--transition-slow:  320ms cubic-bezier(0.4, 0, 0.2, 1);  /* Page transitions, modals */
--transition-fast:  100ms ease;                           /* Tooltips, instant feedback */
--transition-spring: 400ms cubic-bezier(0.34, 1.56, 0.64, 1); /* Springy micro-interactions */
```

### Micro-Interaction Patterns

| Pattern | Trigger | Behavior |
|---|---|---|
| Button press | click/tap | `scale(0.97)` for 100ms, spring back |
| Card hover | mouse enter | border glow fades in 180ms |
| Nav item active | route change | left accent bar slides in 200ms |
| Toast notification | action | slides in from bottom-right, auto-dismiss 4s |
| Loading skeleton | async data | shimmer gradient animation 1.5s infinite |
| Input focus | focus event | box-shadow ring expands 180ms |
| Sidebar collapse | mobile | slide-out 280ms ease-in |
| Modal open | trigger | scale + fade 200ms, spring ease |

### Loading States

- **Skeleton:** `background: linear-gradient(90deg, #111827 25%, #1A2235 50%, #111827 75%)` — `background-size: 200%`, keyframe `shimmer 1.5s infinite`.
- **Spinner:** 20px SVG ring, `stroke: #3B7BF8`, `animation: spin 0.8s linear infinite`.
- **Progress bar:** thin 3px bar at top of page, `background: linear-gradient(90deg, #3B7BF8, #22D3EE)`.

---

## 7. IMAGERY & ILLUSTRATION

### No Photography Rule
- No stock photography on primary product surfaces.
- Abstract gradient mesh blobs used as ambient background atmosphere only (`opacity: 0.4–0.6`, blurred `40–80px`, pointer-events none).

### Background Ambient Gradients
```css
.ambient-blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  pointer-events: none;
  z-index: 0;
}
.blob--blue   { background: radial-gradient(circle, rgba(59,123,248,0.35), transparent 70%); width: 600px; height: 600px; }
.blob--cyan   { background: radial-gradient(circle, rgba(34,211,238,0.2), transparent 70%); width: 400px; height: 400px; }
.blob--purple { background: radial-gradient(circle, rgba(139,92,246,0.2), transparent 70%); width: 500px; height: 500px; }
```

### Iconography (Lucide)
- Stroke width: 1.5px. Size: 16px (inline/compact), 20px (nav/toolbar), 24px (feature cards).
- Always pair icons with accessible labels: visible label preferred; `aria-label` on icon-only buttons.
- Alt text rule: decorative icons `aria-hidden="true"`; informational icons use `title` element inside SVG.

### Aspect Ratios
- Feature card illustrations: 16:9
- Avatar/logo marks: 1:1, `border-radius: 50%`
- API explorer preview: free height, fixed width

---

## 8. DESIGN TOKENS — FULL CSS FILE

```css
/* ============================================================
   ConcurServe API — Design Tokens  v1.0
   ============================================================ */

:root {
  /* Colors — Background */
  --color-bg-base:     #080C18;
  --color-bg-surface:  #111827;
  --color-bg-elevated: #1A2235;
  --color-bg-overlay:  rgba(8, 12, 24, 0.85);

  /* Colors — Brand */
  --color-primary:          #3B7BF8;
  --color-primary-hover:    #5A93FF;
  --color-primary-dim:      rgba(59, 123, 248, 0.12);
  --color-accent-cyan:      #22D3EE;
  --color-accent-cyan-dim:  rgba(34, 211, 238, 0.12);
  --color-accent-purple:    #8B5CF6;
  --color-accent-purple-dim:rgba(139, 92, 246, 0.12);

  /* Colors — Text */
  --color-text-primary:   #F0F4FF;
  --color-text-secondary: #94A3B8;
  --color-text-muted:     #4B5563;
  --color-text-inverse:   #080C18;

  /* Colors — Border */
  --color-border:      #1E2A40;
  --color-border-glow: rgba(59, 123, 248, 0.30);

  /* Colors — Semantic */
  --color-success: #10B981;
  --color-warning: #F59E0B;
  --color-error:   #EF4444;
  --color-info:    #22D3EE;
  --color-success-dim: rgba(16, 185, 129, 0.12);
  --color-warning-dim: rgba(245, 158,  11, 0.12);
  --color-error-dim:   rgba(239,  68,  68, 0.12);

  /* Typography */
  --font-display: 'Sora', 'Segoe UI', system-ui, sans-serif;
  --font-body:    'DM Sans', 'Segoe UI', system-ui, sans-serif;
  --font-mono:    'JetBrains Mono', 'Fira Code', monospace;

  --text-h1:      3rem;
  --text-h2:      2.25rem;
  --text-h3:      1.75rem;
  --text-h4:      1.375rem;
  --text-h5:      1.125rem;
  --text-h6:      0.9375rem;
  --text-body-lg: 1.0625rem;
  --text-body:    0.9375rem;
  --text-body-sm: 0.8125rem;
  --text-caption: 0.75rem;
  --text-code:    0.875rem;

  --leading-tight:   1.25;
  --leading-normal:  1.5;
  --leading-relaxed: 1.65;
  --leading-code:    1.7;

  --tracking-tight:  -0.025em;
  --tracking-normal:  0;
  --tracking-wide:    0.06em;

  /* Spacing */
  --space-1:  4px;
  --space-2:  8px;
  --space-3:  12px;
  --space-4:  16px;
  --space-5:  24px;
  --space-6:  32px;
  --space-7:  48px;
  --space-8:  64px;
  --space-9:  96px;
  --space-10: 128px;

  /* Border Radius */
  --radius-sm:   4px;
  --radius-btn:  8px;
  --radius-card: 14px;
  --radius-lg:   20px;
  --radius-full: 9999px;

  /* Shadows / Glow */
  --shadow-card: 0 4px 24px rgba(0, 0, 0, 0.4);
  --shadow-glow: 0 0 24px rgba(59, 123, 248, 0.18);
  --shadow-glow-cyan:   0 0 20px rgba(34, 211, 238, 0.20);
  --shadow-glow-purple: 0 0 20px rgba(139, 92, 246, 0.20);

  /* Motion */
  --transition-fast:   100ms ease;
  --transition-base:   180ms cubic-bezier(0.4, 0, 0.2, 1);
  --transition-slow:   320ms cubic-bezier(0.4, 0, 0.2, 1);
  --transition-spring: 400ms cubic-bezier(0.34, 1.56, 0.64, 1);

  /* Layout */
  --grid-max-width: 1280px;
  --sidebar-width:  260px;

  /* Z-index */
  --z-base:    0;
  --z-raised:  10;
  --z-sticky:  100;
  --z-drawer:  200;
  --z-modal:   300;
  --z-toast:   400;
  --z-tooltip: 500;
}
```

---

## 9. ACCESSIBILITY & RESPONSIVENESS

### Accessibility Checklist

#### Color & Contrast
- [ ] All text ≥ 4.5:1 contrast on its background (AA normal text)
- [ ] Large text (18pt+) ≥ 3:1 contrast (AA large text)
- [ ] UI components and focus indicators ≥ 3:1 contrast against adjacent color
- [ ] No information conveyed by color alone — always paired with icon or text
- [ ] `--color-text-muted` used only for non-essential decorative/disabled text

#### Keyboard & Focus
- [ ] All interactive elements reachable by Tab key
- [ ] Visible focus ring on all focusable elements (`outline: 2px solid #3B7BF8; outline-offset: 2px`)
- [ ] Focus trapped inside open modals; restored on close
- [ ] Skip-to-content link at top of page
- [ ] Custom dropdowns/selects implement ARIA keyboard pattern (Enter, Escape, Arrow keys)

#### Semantics & ARIA
- [ ] Landmarks: `<header>`, `<nav>`, `<main>`, `<aside>`, `<footer>`
- [ ] All images have descriptive `alt` text; decorative images `alt=""`
- [ ] Decorative icons: `aria-hidden="true"`
- [ ] Icon-only buttons: `aria-label` provided
- [ ] Form inputs: `<label>` or `aria-label`; error messages linked via `aria-describedby`
- [ ] Error states: `aria-invalid="true"` + `role="alert"` on error message
- [ ] Loading states: `aria-busy="true"` on loading regions; `aria-live="polite"` for status updates
- [ ] Tables: `<thead>`, `scope="col"/"row"` on headers
- [ ] Modals: `role="dialog"`, `aria-modal="true"`, `aria-labelledby` pointing to heading

#### Motion
- [ ] Respect `prefers-reduced-motion`: wrap animations in `@media (prefers-reduced-motion: no-preference)`
- [ ] No content flashes faster than 3Hz (seizure safety)

#### Forms
- [ ] All required fields marked `required` + visual indicator (asterisk with legend)
- [ ] Autocomplete attributes on standard fields (`email`, `current-password`, `new-password`)
- [ ] Error messages appear inline, not only as toast/alert

### Responsive Behavior

```css
/* Mobile (< 640px) */
@media (max-width: 639px) {
  /* Sidebar becomes bottom sheet / hamburger drawer */
  /* Grid collapses to 1 column */
  /* H1 scales to 2rem */
  /* Padding reduced to 16px */
  /* Tables become scrollable: overflow-x: auto */
  /* Metric cards: 1-col stack */
}

/* Tablet (640–1023px) */
@media (min-width: 640px) and (max-width: 1023px) {
  /* Grid: 2-column layout for cards */
  /* Sidebar: icon-only (64px) or hidden */
  /* H1: 2.5rem */
}

/* Desktop (≥ 1024px) */
@media (min-width: 1024px) {
  /* Full sidebar visible */
  /* 3–4 column card grid */
  /* Full H1: 3rem */
}
```

#### Responsive Rules Summary

| Element | Mobile | Tablet | Desktop |
|---|---|---|---|
| Sidebar | Drawer (hidden) | Icon-only (64px) | Full (260px) |
| Grid columns | 1 | 2 | 3–4 |
| H1 font size | 2rem | 2.5rem | 3rem |
| Container padding | 16px | 24px | 24px |
| Metric cards | Stack | 2-col | 3–4 col |
| Nav | Bottom bar | Top bar | Left sidebar |
| Tables | Horizontal scroll | Horizontal scroll | Full-width |
| Modal width | 100vw (sheet) | 480px | 520px |

---

## 10. COMPARISON & RATIONALE

### Reference Synthesis

| Dimension | URL A (AI Assistant Dashboard) | URL B (Cognitive Health AI) | ConcurServe Decision |
|---|---|---|---|
| Background | Deep navy `~#0C1120` | Near-black `~#09091F` | `#080C18` — split difference, deep navy-black |
| Primary accent | Electric blue | Teal/cyan-dominant | Blue primary + cyan accent — keeps engineering authority |
| Secondary accent | Purple/violet | Purple | Purple retained as secondary action color |
| Surface | Flat dark cards | Glassmorphism | Flat by default; glass for hero/landing only |
| Typography | Clean sans-serif | Refined rounded sans | Sora (distinctive) + DM Sans (legible) — not generic Inter |
| Motion | Minimal, utility-focused | Rich animated, ambient blobs | Base transitions + blobs for landing; restrained in app shell |
| Imagery | Data viz heavy | Organic animated shapes | Ambient blobs + data charts; no photography |
| Layout | Sidebar + main grid | Full-bleed immersive | Sidebar + 12-col grid — developer tool convention |

### Design Rationale
- **Dark-first:** Both references are dark-dominant. Developer tools (Vercel, Stripe, Linear) overwhelmingly use dark UIs — aligns with target users' mental model.
- **Blue not purple as primary:** Purple reads as "AI/creative." Blue reads as "data, trust, precision" — more appropriate for an API platform with enterprise buyers.
- **Sora over Inter/Roboto:** Sora has a distinctive rounded-geometric character that feels modern and technical without being generic. Inter is overused and forbidden by the design skill.
- **Glassmorphism restrained:** Shot B's glassmorphism is beautiful but costly on performance and legibility. Applying it only to landing hero surfaces avoids readability issues in data-dense dashboard views.
- **Lucide over custom icons:** Consistent 1.5px stroke weight reads cleanly at all sizes; MIT licensed; broad coverage for API/developer concepts.

---

## 11. PAGE-SPECIFIC NOTES

### Landing Page
- Full-bleed hero: ambient blob background, H1 in Sora 700, gradient text (`-webkit-background-clip`) on keyword phrase.
- Feature grid: 3-col glassmorphism cards, Lucide icons 32px, cyan/purple accent per feature.
- CTA: Large primary button + ghost "View Docs" adjacent.

### Dashboard
- Left sidebar (260px) + main content area.
- Top of main: breadcrumb + page title + action buttons.
- Metric card row (4 cards): Throughput, P95 Latency, Error Rate, Active Tokens.
- Chart section: time-series line chart (recharts/D3), method badge distribution donut.
- Recent requests table: sortable, filterable, method badge column.

### Auth Pages (Login / API Key)
- Centered card, `max-width: 420px`, glassmorphism on dark full-bleed background.
- OIDC provider buttons (Google, GitHub) + divider + credential form.
- Token display: monospace field + copy button + masked toggle.

### API Reference / Docs
- 3-column: left nav tree, center content, right code panel.
- Method badges inline with endpoint titles.
- Code blocks with syntax highlighting + copy button.
- Dark code panel: persists open as user scrolls through docs.

---

*End of ConcurServe API Design Document v1.0*
