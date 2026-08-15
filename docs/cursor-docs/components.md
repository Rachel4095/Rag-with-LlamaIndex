## Core Components and Logic

This document describes the main functions, components, and utilities in the codebase and how they interact.

---

## `App` Component (`src/App.jsx`)

**Responsibility**: Top‑level container that owns the transaction list state and wires together the rest of the UI.

### Key Constants and Hooks

- `STORAGE_KEY = 'expense_tracker_transactions'`
  - Fixed key used to persist transactions in `localStorage`.
  - Must remain stable once deployed to avoid losing user data.

- `const [transactions, setTransactions] = useLocalStorage(STORAGE_KEY, []);`
  - Initializes state with the persisted transactions array from `localStorage`, or an empty array on first run.

### Event Handlers

- `handleAdd(transaction)`
  - **Input**: A fully constructed transaction object.
  - **Behavior**:
    - Prepends the new transaction to the existing list:
      - `setTransactions((prev) => [transaction, ...prev]);`
    - By prepending, the newest transaction appears first in the UI.
  - **Side effects**:
    - Through `useLocalStorage`, the updated array is written to `localStorage`.

- `handleDelete(id)`
  - **Input**: `id` of the transaction to remove.
  - **Behavior**:
    - Filters out the matching transaction:
      - `setTransactions((prev) => prev.filter((t) => t.id !== id));`
  - **Side effects**:
    - `useLocalStorage` persists the filtered array in `localStorage`.

### Render Structure

- Header: title and subtitle, explaining that data is saved locally in the browser.
- `Summary`:
  - Receives `transactions`.
  - Displays aggregate metrics derived from utility functions.
- Dashboard grid:
  - Left (on wider screens): `TransactionList` with `transactions` and `onDelete`.
  - Right: `AddTransactionForm` with `onAdd`.

---

## `AddTransactionForm` (`src/components/AddTransactionForm.jsx`)

**Responsibility**: Collect and validate user input for new income/expense records and emit normalized transaction objects upstream.

### Local State

- `description: string`
- `amount: string` (kept as text until validation/parsing).
- `type: 'income' | 'expense'` (defaults to `'expense'`).
- `errors: { description?: string; amount?: string }`

### Validation Logic

`validate()`:

- Trims and checks `description`:
  - If empty, adds `errors.description = 'יש להזין תיאור'`.
- Parses `amount` via `parseFloat(amount)`:
  - Invalid if `isNaN(parsed)`, `parsed <= 0`, or not finite.
  - On validation failure, sets `errors.amount = 'יש להזין סכום חיובי תקין'`.
- Returns the collected `errs` object.

This ensures that:

- Only positive numeric amounts are accepted.
- Description cannot be blank or whitespace‑only.

### Submit Handler

`handleSubmit(e)`:

1. Calls `e.preventDefault()` to keep the SPA behavior.
2. Runs `validate()` and, if there are errors:
   - Updates `errors` state and aborts.
3. On success, constructs a transaction object:
   - `id`: `crypto.randomUUID()`.
   - `description`: trimmed text.
   - `amount`: `parseFloat(amount)` (number).
   - `type`: selected from the dropdown.
   - `date`: `new Date().toISOString()`.
4. Calls `onAdd(transaction)` (provided by `App`).
5. Resets local state to initial values and clears `errors`.

### Rendered Form

- Text input for description (with required indicator and error display).
- Numeric input for amount:
  - `type="number"`, `min="0.01"`, `step="0.01"`.
  - Error message below the field when invalid.
- Select for transaction type (income vs expense).
- Primary submit button (`הוסף רשומה`) spanning full width.

---

## `TransactionList` and `TransactionItem` (`src/components/TransactionList.jsx`)

**Responsibility**: Present the list of transactions, handle empty states, sorting, and deletions with user confirmation.

### `TransactionItem`

- **Props**:
  - `transaction`: `{ id, description, amount, type, date }`.
  - `onDelete(id: string)`.

- **Local Helpers**:
  - `handleDelete()`:
    - Shows `window.confirm` with the transaction description.
    - Only calls `onDelete(id)` if the user confirms.
  - `formattedDate`:
    - Derived via `new Date(date).toLocaleDateString('he-IL', { day: '2-digit', month: '2-digit', year: 'numeric' })`.

- **Render**:
  - Description and metadata (type label + formatted date).
  - Amount:
    - Uses `formatCurrency(amount)` utility.
    - Prefixed with `'−'` for expenses and `'+'` for income.
  - Delete button:
    - Styled as a danger button.
    - Includes an emoji icon (`🗑`) and ARIA label with the description for accessibility.

### `TransactionList`

- **Props**:
  - `transactions: Array<Transaction>`.
  - `onDelete(id: string)`.

- **Empty State**:
  - If `transactions.length === 0`, renders a centered message encouraging the user to add their first record.

- **Sorting**:
  - Creates a shallow copy: `const sorted = [...transactions];`
  - Sorts by date descending:
    - `(a, b) => new Date(b.date) - new Date(a.date)`.

- **Render**:
  - `<ul>` with class `transaction-list`.
  - Maps over `sorted` and renders a `TransactionItem` per transaction, passing `onDelete`.

---

## `Summary` (`src/components/Summary.jsx`)

**Responsibility**: Compute and display aggregated financial metrics (total income, total expenses, balance) with semantic styling.

### Inputs and Dependencies

- **Props**:
  - `transactions: Array<Transaction>`.

- **Utility Functions**:
  - `calcTotalIncome(transactions)`.
  - `calcTotalExpense(transactions)`.
  - `calcBalance(transactions)`.
  - `formatCurrency(amount)`.

### Derived Values

- `income = calcTotalIncome(transactions);`
- `expense = calcTotalExpense(transactions);`
- `balance = calcBalance(transactions);`
- `balanceClass`:
  - Positive balance → `'summary-card--balance-positive'`.
  - Negative balance → `'summary-card--balance-negative'`.
  - Zero balance → empty string (neutral styling).

### Render

- Three “summary cards” in a grid:
  - **Income card**:
    - Label: "סך הכנסות".
    - Amount: `formatCurrency(income)`.
  - **Expense card**:
    - Label: "סך הוצאות".
    - Amount: `formatCurrency(expense)`.
  - **Balance card**:
    - Label: "יתרה".
    - Amount: `formatCurrency(balance)`.
    - Additional class from `balanceClass` controls colour (positive/negative).

---

## `useLocalStorage` Hook (`src/hooks/useLocalStorage.js`)

**Responsibility**: Provide a `useState`‑like API whose state is automatically synchronized with `localStorage`.

### Signature

```js
useLocalStorage(key: string, initial: any): [any, (valueOrUpdater) => void]
```

### Initialization

- Uses lazy initialization in `useState`:
  - On first render:
    - Attempts to read `window.localStorage.getItem(key)`.
    - If there is stored data:
      - Parses JSON and returns the parsed value.
    - On error or missing data:
      - Logs a console error (for debugging).
      - Returns the `initial` value.

### Setter Logic

- `setValue(valueOrUpdater)`:
  - If `valueOrUpdater` is a function, calls it with the current `storedValue` (mirroring `setState` semantics).
  - Otherwise, treats `valueOrUpdater` as the new value directly.
  - Updates React state with the resolved value.
  - Serializes the new value to JSON and writes to `window.localStorage` under the same `key`.
  - Catches and logs errors to avoid breaking the UI if `localStorage` is unavailable or quota is exceeded.

---

## Calculation Utilities (`src/utils/calculations.js`)

**Responsibility**: Encapsulate all financial computations in pure, easily testable functions.

### `calcTotalIncome(transactions)`

- Filters transactions where `t.type === 'income'`.
- Reduces the filtered list with `sum + t.amount`, starting from `0`.
- Returns the numeric total income.

### `calcTotalExpense(transactions)`

- Filters transactions where `t.type === 'expense'`.
- Reduces similarly to compute total expenses.

### `calcBalance(transactions)`

- Returns `calcTotalIncome(transactions) - calcTotalExpense(transactions)`.
- Serves as the single source of truth for balance calculations across the app.

All three functions:

- Assume that `amount` is a `number` (not a string).
- Are free of side effects and suitable for unit testing.

---

## Currency Formatting Utility (`src/utils/formatCurrency.js`)

**Responsibility**: Convert raw numeric values into formatted currency strings consistent with the app’s locale and currency.

### `formatCurrency(amount)`

- Uses `new Intl.NumberFormat('he-IL', { style: 'currency', currency: 'ILS', minimumFractionDigits: 2, maximumFractionDigits: 2 })`.
- Returns a localized string, e.g. `‏₪1,234.50`.
- All components displaying monetary amounts rely on this helper to ensure consistent formatting.

---

## Styling and Layout (`src/index.css`)

Although not JavaScript logic, `index.css` underpins the visual semantics of many components:

- **CSS custom properties** define:
  - Brand colours, semantic colours (income/expense/neutral), backgrounds, borders, text colours, and spacing.
- **Layout classes**:
  - `.app-wrapper`, `.app-header`, `.dashboard-grid` define page‑level layout and responsive behavior.
- **Component styles**:
  - `.summary-grid`, `.summary-card`, and balance modifier classes correspond to the `Summary` component’s UI.
  - `.form-field`, `.field-error`, `.btn`, `.btn-primary`, `.btn-danger` support the form and buttons in `AddTransactionForm` and `TransactionList`.
  - `.transaction-list`, `.transaction-item`, and related classes provide structure and visual differentiation for rows in `TransactionList`.

These styles are tightly coupled to the component structure described above and are part of the user‑facing behavior (e.g. colour meaning for positive vs negative balance).

