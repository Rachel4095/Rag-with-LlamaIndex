# Setup Guide — Expense & Income Tracker

> Last updated: 2026-03-15

---

## 1. Prerequisites

Before you begin, make sure the following tools are installed on your machine:

| Tool | Minimum Version | Install Link |
|------|----------------|--------------|
| Node.js | 18.x LTS | https://nodejs.org |
| npm | 9.x (bundled with Node) | — |
| Git | 2.x | https://git-scm.com |

Verify your installations:

```bash
node --version   # should print v18.x.x or higher
npm --version    # should print 9.x.x or higher
git --version    # should print git version 2.x.x
```

---

## 2. Clone / Open the Project

If the project is hosted in a Git repository:

```bash
git clone <YOUR_REPO_URL>
cd "Preliminary project"
```

If you are working from an existing local folder, open it in VS Code:

```bash
code "Preliminary project"
```

---

## 3. Install Dependencies

From the project root (where `package.json` lives):

```bash
npm install
```

This will install all packages listed in `package.json`, including:
- `react` and `react-dom`
- `vite` (dev server & bundler)
- `@vitejs/plugin-react`

> **Note:** Never commit the `node_modules/` folder. It is excluded via `.gitignore`.

---

## 4. Run the Development Server

```bash
npm run dev
```

Vite will start a local dev server. You should see output similar to:

```
  VITE v5.x.x  ready in ~300 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: http://192.168.x.x:5173/
```

Open **http://localhost:5173** in your browser to view the app.

The dev server supports **Hot Module Replacement (HMR)** — changes to source files are reflected immediately without a full page reload.

---

## 5. Build for Production

```bash
npm run build
```

Output is placed in the `dist/` folder. Preview locally:

```bash
npm run preview
```

---

## 6. Project Structure

```
Preliminary project/
├── docs/                        ← All project documentation (you are here)
│   ├── setup-guide.md
│   ├── architecture-decisions.md
│   ├── ui-rules.md
│   └── sensitive-warnings.md
├── src/
│   ├── components/
│   │   ├── AddTransactionForm.jsx
│   │   ├── Summary.jsx
│   │   └── TransactionList.jsx
│   ├── hooks/
│   │   └── useLocalStorage.js
│   ├── utils/
│   │   ├── calculations.js
│   │   └── formatCurrency.js
│   ├── App.jsx
│   ├── main.jsx
│   └── index.css
├── index.html
├── vite.config.js
└── package.json
```

---

## 7. Environment Variables

This MVP uses **no backend** and no secret keys. All data is persisted in the browser's `localStorage`.

If future versions require a backend, create a `.env` file:

```bash
VITE_API_BASE_URL=https://your-api.example.com
```

Only variables prefixed with `VITE_` are exposed to the client bundle.

---

## 8. Common Troubleshooting

| Problem | Likely Cause | Fix |
|---------|-------------|-----|
| `npm install` fails | Wrong Node version | Switch to Node 18 via `nvm use 18` |
| Port 5173 already in use | Another process | `npm run dev -- --port 3000` |
| LocalStorage data lost | Cleared browser data | Expected — client-only MVP |
| Blank page after build | Wrong `base` in vite.config | Set `base: './'` in `vite.config.js` |

---

## 9. Linting

```bash
npm run lint
```

All new code should pass linting before committing.
