# Sensitive Warnings — Expense & Income Tracker

> Last updated: 2026-03-15  
> Read this file **before** touching any of the listed areas.  
> Violations may introduce silent data corruption or irreversible user-facing bugs.

---

## SW-001 — Total Calculation Logic

**File:** `src/utils/calculations.js`  
**Functions:** `calcBalance()`, `calcTotalIncome()`, `calcTotalExpense()`

### ⚠️ Warning

**Do NOT modify the total calculation logic without first writing or updating a unit test.**

These functions are the single source of truth for every monetary figure in the app. A subtle bug — treating an expense as income, rounding incorrectly, or filtering on the wrong field — will produce **incorrect financial totals** shown to the user. This is the most critical failure mode of an expense tracker.

### Rules

1. Any change requires a corresponding test in `src/utils/calculations.test.js`.
2. Required edge-case coverage:
   - Empty list → balance is `0`, not `NaN` or `undefined`.
   - Only income → expense total is `0`.
   - Only expenses → income total is `0`.
   - Negative balance (expenses > income).
   - Very large numbers → check for floating-point precision issues.
3. Run `npm run test` and confirm all tests pass before committing.

### Correct Pattern

```js
// ✅ Safe — filters before summing
export const calcTotalIncome = (transactions) =>
  transactions
    .filter((t) => t.type === 'income')
    .reduce((sum, t) => sum + t.amount, 0);

// ❌ Dangerous — missing filter, sums everything regardless of type
export const calcTotalIncome = (transactions) =>
  transactions.reduce((sum, t) => sum + t.amount, 0);
```

---

## SW-002 — Currency Formatting

**File:** `src/utils/formatCurrency.js`  
**Function:** `formatCurrency(amount)`

### ⚠️ Warning

**Do NOT change the locale (`he-IL`) or currency code (`ILS`) without reviewing all display components.**

Changing either parameter affects: symbol position, thousands separator, and decimal separator — a cascading effect on every component that renders a monetary amount.

### Rules

1. To add multi-currency support, introduce a `currency` parameter with `'ILS'` as default — do **not** change the existing call signature.
2. The function must always return a `string`. Components must never format amounts themselves.
3. Always pass a `Number` primitive, not a pre-formatted string.

---

## SW-003 — LocalStorage Key Name

**File:** `src/hooks/useLocalStorage.js`, `src/App.jsx`  
**Constant:** `STORAGE_KEY = 'expense_tracker_transactions'`

### ⚠️ Warning

**Do NOT rename the localStorage key after the app has been deployed or shared with users.**

Renaming the key causes every existing user's data to become silently invisible — the app will appear empty while the old data remains stranded under the old key with no way to recover it.

### Rules

1. The key `'expense_tracker_transactions'` is **frozen**.
2. If the stored data structure changes (new required field), implement a **migration function** that runs on startup: reads old data, transforms it, writes it back under the same key.
3. Never create multiple separate keys for different concerns — extend the single object.

---

## SW-004 — Transaction ID Generation

**File:** `src/components/AddTransactionForm.jsx`

### ⚠️ Warning

**Do NOT use array index as a transaction ID.**

Using `index` as an ID causes bugs when transactions are deleted: indices shift, components re-render incorrectly, and stored references go stale.

### Rules

1. IDs must be generated with `crypto.randomUUID()`.
2. IDs are generated **once** at creation and stored on the transaction object.
3. IDs are immutable — never regenerate or reassign an ID to an existing transaction.

```js
// ✅ Correct
const newTransaction = {
  id: crypto.randomUUID(),
  description,
  amount,
  type,
  date: new Date().toISOString(),
};

// ❌ Wrong
const newTransaction = { id: transactions.length, ... };
```

---

## SW-005 — Deletion Without Confirmation

**File:** `src/components/TransactionList.jsx`

### ⚠️ Warning

**The delete action MUST require explicit user confirmation.**

`localStorage` has no trash or undo. Immediate deletion means permanent, unrecoverable data loss.

### Rules

1. Every delete button must call `window.confirm()` (or a custom modal) before invoking the delete handler.
2. The confirmation message must name the item: `` `האם למחוק את הרשומה: ${description}?` ``
3. Bulk-delete (future feature) must show how many records will be deleted.

---

## SW-006 — Amount Input Validation

**File:** `src/components/AddTransactionForm.jsx`

### ⚠️ Warning

**Never trust the raw string from `<input type="number">` — always parse and validate before storing.**

### Rules

1. Parse with `parseFloat(value)` and check `isNaN(result)`.
2. Reject `0`, negative values, and non-finite values (`Infinity`, `-Infinity`).
3. Store amounts as `number` primitives, **never** strings.
4. Display validation errors inline (see `ui-rules.md § 5.1`).

```js
// ✅ Safe
const parsed = parseFloat(rawInput);
if (isNaN(parsed) || parsed <= 0 || !isFinite(parsed)) {
  setError('יש להזין סכום חיובי תקין');
  return;
}
```

---

## General Contributor Checklist

Before opening a pull request touching any of the areas above:

- [ ] All calculation-related tests pass (`npm run test`).
- [ ] App manually tested in RTL mode — direction confirmed visually.
- [ ] No hard-coded colour values introduced (see `ui-rules.md § 2`).
- [ ] The `localStorage` key has NOT been changed.
- [ ] Delete actions still show a confirmation dialog.
- [ ] Amount inputs reject `0`, negative, and non-numeric values.
