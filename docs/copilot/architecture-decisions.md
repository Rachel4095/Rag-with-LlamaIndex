# Architecture Decisions — Expense & Income Tracker

> Last updated: 2026-03-15  
> Status: Active MVP — initial code complete, dev server verified at http://localhost:5173

---

## Overview

This document records every significant technology and design decision for this project using the lightweight **Architecture Decision Record (ADR)** pattern.

---

## ADR-001 — Frontend Framework: React 18

**Decision:** Use **React 18** as the UI library.

**Reasoning:**
- The component model (functional components + hooks) maps naturally to the dashboard's widget-based UI (`<TransactionList>`, `<AddTransactionForm>`, `<Summary>`).
- React's one-way data flow makes state bugs easy to trace — critical for financial data.
- Massive ecosystem: date pickers, chart libraries, and form utilities all have first-class React support.

**Alternatives considered:**
- **Vue 3** — equally capable but team has stronger React experience.
- **Vanilla JS** — ruled out; managing DOM updates manually slows iteration significantly.

---

## ADR-002 — Build Tool: Vite 5

**Decision:** Use **Vite 5** for bundling and local development.

**Reasoning:**
- Native ES Modules in development → near-instant startup (~300 ms verified) and sub-100 ms HMR.
- Zero-configuration React setup via `@vitejs/plugin-react`.
- Rollup under the hood for well-optimised, tree-shaken production bundles.

**Alternatives considered:**
- **Create React App** — deprecated by the React team; Webpack startup is noticeably slower.
- **Parcel** — good defaults but less React community adoption.

---

## ADR-003 — Data Persistence: Browser LocalStorage

**Decision:** Persist all transaction data using the **browser `localStorage` API** via a custom `useLocalStorage` hook.

**Reasoning:**
- No backend, no database — eliminates infrastructure cost and deployment complexity for an MVP.
- Synchronous and universally available in all modern browsers.
- ~5 MB limit is more than sufficient for thousands of transactions.
- The hook exposes a React-state-like API so components are ignorant of the storage mechanism — trivial to swap for an API call later.

**Risks:**
- Data not synced across devices → acceptable for MVP.
- Data lost if user clears browser storage → mitigated by planned CSV export feature.

---

## ADR-004 — Styling: Plain CSS with Custom Properties

**Decision:** **Plain CSS** with **CSS custom properties** (variables). No CSS-in-JS or utility-class framework.

**Reasoning:**
- Zero runtime overhead.
- CSS custom properties make the RTL requirement and colour palette easy to maintain in one place (`index.css`).
- `direction: rtl` on `:root` correctly reflows the entire layout in one rule.

**Alternatives considered:**
- **Tailwind CSS** — utility-first paradigm conflicts with the RTL rule being clearly owned by one file.
- **Styled-components** — unnecessary complexity for a small MVP.

---

## ADR-005 — State Management: React Built-in Hooks Only

**Decision:** `useState`, `useContext`, `useReducer` only. No external state library.

**Reasoning:**
- State surface is small: one list of transactions + derived totals.
- Adding Redux / Zustand at MVP stage would be premature optimisation.

**When to revisit:** Multiple users, budget categories, currency conversion, or recurring transactions → migrate to **Zustand**.

---

## ADR-006 — Language: JavaScript (JSX)

**Decision:** Write the MVP in **JavaScript with JSX**. TypeScript deferred.

**Reasoning:** Faster bootstrapping. The project can be incrementally migrated by renaming `.jsx` → `.tsx`.

---

## ADR-007 — Currency Formatting: `Intl.NumberFormat`

**Decision:** Use the native **`Intl.NumberFormat`** API.

**Reasoning:** Built into the browser, no external dependency, locale-aware.

```js
new Intl.NumberFormat('he-IL', { style: 'currency', currency: 'ILS' }).format(1234.5)
// → "‏₪1,234.50"
```

**Warning:** See `sensitive-warnings.md → SW-002` before modifying formatting logic.

---

## ADR-008 — ID Generation: `crypto.randomUUID()`

**Decision:** Use **`crypto.randomUUID()`** for transaction IDs.

**Reasoning:** Built into modern browsers, cryptographically random, no library needed. Array index must NOT be used as ID (see `sensitive-warnings.md → SW-004`).

---

## Tech Stack Summary

| Concern | Technology | Version |
|---------|-----------|---------|
| UI Library | React | 18.x |
| Build / Dev | Vite | 5.x |
| Language | JavaScript (JSX) | ES2022 |
| Styling | Plain CSS + CSS Variables | — |
| Persistence | Browser localStorage | — |
| State | React useState / useContext | built-in |
| Formatting | Intl.NumberFormat | built-in |
| ID generation | crypto.randomUUID | built-in |
| Linting | ESLint + eslint-plugin-react | 8.x |
