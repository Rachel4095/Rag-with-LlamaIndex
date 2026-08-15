## Architecture Overview

This project is a **single-page React application** built with **Vite**. It implements a client‑side **income and expense tracker** that stores all data in the browser via `localStorage` (no backend).

- **Build tool**: Vite (`vite.config.js`) with the React plugin.
- **Runtime**: React 18 with `react-dom/client`.
- **Language & module system**: Modern JavaScript (ES modules, JSX).
- **Styling**: Global CSS in `index.css`, using CSS custom properties as a design system.
- **Persistence**: `window.localStorage` through a custom hook.

## Project Structure

- **`index.html`**
  - HTML shell loaded by Vite.
  - Sets `lang="he"` and `dir="rtl"` (right‑to‑left layout).
  - Mounts the React tree into the `#root` element and loads `src/main.jsx`.

- **`src/main.jsx`**
  - Entry point for the React app.
  - Creates the React root and renders the top‑level `App` component inside `React.StrictMode`.

- **`src/App.jsx`**
  - Top‑level UI and state orchestration.
  - Uses the `useLocalStorage` hook to load and persist the `transactions` array under a **fixed storage key** (`expense_tracker_transactions`).
  - Passes data and callbacks into three main child components:
    - `Summary` for aggregate financial metrics.
    - `AddTransactionForm` for creating new records.
    - `TransactionList` for browsing and deleting existing records.
  - Layout:
    - Header section with title and description.
    - Summary row with three metric cards.
    - Two‑column “dashboard” grid: form (add transaction) and list (transaction history).

- **`src/components/Summary.jsx`**
  - Stateless presentation component that computes and displays:
    - Total income.
    - Total expenses.
    - Overall balance.
  - Delegates numeric computations to pure helpers in `src/utils/calculations.js`.
  - Formats monetary values via `formatCurrency`.
  - Uses conditional CSS classes to colour the balance card depending on whether the balance is positive, negative, or zero.

- **`src/components/AddTransactionForm.jsx`**
  - Controlled form for creating a new transaction.
  - Manages local form state (`description`, `amount`, `type`, `errors`) via `useState`.
  - Validates inputs on submit and, on success, calls `onAdd` (provided by `App`) with a normalized transaction object.

- **`src/components/TransactionList.jsx`**
  - Responsible for **displaying transactions** and handling delete actions.
  - Renders an empty state when there are no records.
  - Sorts transactions by date (newest first) before rendering.
  - Delegates the rendering of each row to an internal `TransactionItem` component, which also owns the deletion confirmation dialog.

- **`src/hooks/useLocalStorage.js`**
  - Custom React hook that wraps `useState` and synchronizes a piece of state with `localStorage`.
  - Encapsulates JSON serialization/deserialization and error handling.
  - Used by `App` to make the transaction list persistent across page reloads.

- **`src/utils/calculations.js`**
  - Pure functional utilities encapsulating all **financial calculations**:
    - `calcTotalIncome`
    - `calcTotalExpense`
    - `calcBalance`
  - Operate on the `transactions` array and are intentionally side‑effect free.

- **`src/utils/formatCurrency.js`**
  - Utility to format numeric amounts using the `Intl.NumberFormat` API for the `he-IL` locale and `ILS` currency.

- **`src/index.css`**
  - Global stylesheet defining:
    - CSS custom properties (colour palette, spacing scale).
    - Base reset styles and RTL alignment.
    - Layout rules for the page, header, cards, and dashboard grid.
    - Presentation styles for summary cards, form controls, buttons, transaction list items, and empty states.

## Data Model and Flow

### Transaction Shape

Each transaction object has the following structure:

- `id`: string – unique identifier generated via `crypto.randomUUID()`.
- `description`: string – human‑readable description of the income/expense.
- `amount`: number – positive numeric value in ILS.
- `type`: `'income' | 'expense'`.
- `date`: string – ISO timestamp (created via `new Date().toISOString()`).

### High-Level Data Flow

1. On initial load, `App` calls `useLocalStorage(STORAGE_KEY, [])`:
   - Reads the JSON blob from `localStorage` (if present) and parses it.
   - Falls back to the provided initial value (`[]`) on first load or if parsing fails.
2. The `transactions` state is propagated to:
   - `Summary` for aggregations.
   - `TransactionList` for rendering and deletion.
3. When the user submits the form in `AddTransactionForm`:
   - The component validates the input.
   - On success, it calls `onAdd(transaction)` with a freshly constructed transaction object.
   - `App` prepends this object to the `transactions` array and updates state via `setTransactions`.
   - `useLocalStorage` writes the new array into `localStorage`.
4. When the user deletes a transaction in `TransactionList`:
   - `TransactionItem` shows a browser confirmation dialog.
   - If confirmed, the `onDelete` callback from `App` is invoked with the transaction `id`.
   - `App` filters the `transactions` array and updates state.
   - `useLocalStorage` persists the updated array.

## Technologies and Key Design Decisions

- **React components as clear boundaries**:
  - `App` is responsible for state and orchestration.
  - Presentational components (`Summary`, `TransactionList`, `AddTransactionForm`) receive data and callbacks via props.
  - Hooks and utilities (`useLocalStorage`, `calculations`, `formatCurrency`) encapsulate reusable logic.

- **No backend / API layer**:
  - All data lives in the browser.
  - `localStorage` is the single persistence mechanism, which simplifies deployment but also means:
    - No cross‑device syncing.
    - User data is tied to the specific browser/device.

- **RTL and localization choices**:
  - `index.html` sets RTL direction and Hebrew language.
  - `index.css` applies RTL layout and Hebrew typography.
  - `formatCurrency` is locked to `he-IL` and `ILS`, and textual labels in the UI are in Hebrew.

- **Styling system**:
  - Centralized theme using CSS custom properties for colours and spacing.
  - Reusable utility‑like classes for cards, buttons, and list items.
  - Summary cards and transaction items encode business semantics (income vs expense vs balance) into visual styling.

- **Safety and consistency rules (from inline comments)**:
  - `useLocalStorage` warns not to change storage keys after deployment.
  - Calculation and currency formatting utilities should not be changed without updating tests or documentation.
  - Deletion flow and validation rules are explicitly referenced in documentation under `docs/`.

