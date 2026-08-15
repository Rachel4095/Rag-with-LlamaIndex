# UI Rules — Expense & Income Tracker

> Last updated: 2026-03-15  
> These rules are **mandatory** for all contributors. Deviations require an explicit ADR update.

---

## 1. Layout Direction — RTL (Right-to-Left)

### Rule 1.1 — Global RTL

**The entire application UI MUST be Right-to-Left.**

This is a hard, non-negotiable requirement. The app targets Hebrew-speaking users.

Implementation in `src/index.css`:

```css
:root {
  direction: rtl;
}

html, body {
  direction: rtl;
  text-align: right;
}
```

The `lang` and `dir` attributes on the HTML element must be set in `index.html`:

```html
<html lang="he" dir="rtl">
```

### Rule 1.2 — No Overriding Direction

No component may apply `direction: ltr` unless wrapping content that is **inherently** LTR (e.g., a URL or ISO currency code). Any exception must include an inline comment explaining the reason.

### Rule 1.3 — Flexbox and RTL

Prefer `flex-start` / `flex-end` over `left` / `right` so RTL is respected automatically.

```css
/* ✅ Correct */
.toolbar { justify-content: flex-start; }

/* ❌ Avoid */
.toolbar { text-align: left; }
```

---

## 2. Colour Palette

All colours are defined as CSS custom properties in `src/index.css` and **must never be hard-coded** in component files.

```css
:root {
  /* Brand */
  --color-primary:         #2D6A4F;   /* deep green — header, primary actions */
  --color-primary-light:   #52B788;   /* lighter green — hover states */
  --color-primary-dark:    #1B4332;   /* dark green — active states */

  /* Semantic */
  --color-income:          #40916C;   /* income rows */
  --color-expense:         #E63946;   /* expense rows, errors, required stars */
  --color-neutral:         #6C757D;   /* secondary text */

  /* Backgrounds */
  --color-bg:              #F8F9FA;   /* page background */
  --color-surface:         #FFFFFF;   /* card / panel */
  --color-border:          #DEE2E6;   /* dividers, input borders */

  /* Text */
  --color-text-primary:    #212529;
  --color-text-secondary:  #6C757D;
  --color-text-on-primary: #FFFFFF;
}
```

```css
/* ✅ Correct */
.btn-primary { background-color: var(--color-primary); }

/* ❌ Wrong */
.btn-primary { background-color: #2D6A4F; }
```

---

## 3. Typography

| Element | Size | Weight |
|---------|------|--------|
| Page title (`h1`) | 1.75rem | 700 |
| Section heading (`h2`) | 1.25rem | 600 |
| Body text | 1rem | 400 |
| Caption / label | 0.875rem | 400 |
| Currency amount | 1rem, monospace | 600 |

System font stack (no external font dependency):

```css
font-family: 'Segoe UI', Arial, 'Helvetica Neue', sans-serif;
```

---

## 4. Spacing System

All margins, padding, and gaps must be multiples of 4 px, using the CSS variables:

```css
--space-1: 0.25rem;  /* 4px  */
--space-2: 0.5rem;   /* 8px  */
--space-3: 0.75rem;  /* 12px */
--space-4: 1rem;     /* 16px */
--space-6: 1.5rem;   /* 24px */
--space-8: 2rem;     /* 32px */
```

---

## 5. Component Rules

### 5.1 — Forms

- Labels appear **above** inputs (not inline).
- Required fields carry an asterisk `*` in `--color-expense`.
- Error messages appear **below** the input in `--color-expense`.
- Submit button is aligned to the **logical end** (left side in RTL layout).

### 5.2 — Transaction List

- Income rows: `border-right: 4px solid var(--color-income)` *(right in RTL = visually prominent side)*.
- Expense rows: `border-right: 4px solid var(--color-expense)`.
- Amounts formatted via `formatCurrency()` utility — never formatted inline in JSX.

### 5.3 — Summary Cards

| Balance | Card style |
|---------|-----------|
| Positive | `--color-income` top border + green amount |
| Negative | `--color-expense` top border + red amount |
| Zero | default surface |

### 5.4 — Buttons

| Variant | Background | Text colour |
|---------|-----------|-------------|
| Primary | `--color-primary` | `--color-text-on-primary` |
| Danger | transparent + border `--color-expense` | `--color-expense` (fills on hover) |
| Ghost | transparent | `--color-primary` |

---

## 6. Accessibility

- All interactive elements must be keyboard-accessible.
- Colour must **never** be the sole indicator of meaning — always pair with a text label.
- Minimum contrast: **4.5:1** (WCAG AA) for normal text.
- Every `<input>` must have an associated `<label>` with matching `htmlFor` / `id`.
- Delete buttons must have descriptive `aria-label` attributes.

---

## 7. Responsive Breakpoints

Mobile-first. The two-column grid activates at 768 px:

```css
@media (min-width: 768px) {
  .dashboard-grid {
    grid-template-columns: 1fr 2fr;
  }
}
```

---

## 8. Icons

Use **Unicode symbols or inline SVG** only. No external icon font libraries at MVP stage.

- Add: `＋`
- Delete: `🗑`
- Income indicator: `＋` prefix on amount
- Expense indicator: `－` prefix on amount
