# LLM SQL Debugger

A Claude-powered tool that takes a broken SQL query + its error message, explains what went wrong in plain English, suggests a corrected query, and shows a clean diff. Available as both a **web app** and a **VS Code extension**.

> Built for data engineers and analysts who spend too long decoding cryptic database error messages.

---

## Demo

**Input:**
```sql
SELECT user_id, COUNT(*) FROM orders GROUP BY user_id HAVING revenue > 1000
```
**Error:** `Column 'revenue' is invalid in the HAVING clause because it is not contained in either an aggregate function or the GROUP BY clause.`

**Output:**
```
The HAVING clause references 'revenue', but that column isn't in your SELECT
or GROUP BY — SQL can't find it at that stage of execution. You probably
meant to aggregate it (e.g. SUM(revenue)) before filtering.

Fixed query:
  SELECT user_id, SUM(revenue) AS revenue
  FROM orders
  GROUP BY user_id
  HAVING SUM(revenue) > 1000
```

---

## Features

- **Plain-English explanations** — no jargon, just what actually went wrong
- **Auto-corrected query** — Claude rewrites the query with the fix applied
- **Diff view** — side-by-side or inline diff of original vs fixed
- **Dialect support** — works with SQL Server, PostgreSQL, MySQL, Snowflake, BigQuery
- **VS Code extension** — right-click any `.sql` file → "Debug with LLM"
- **History panel** — browse past debug sessions in the web UI

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| AI | Anthropic Claude API (claude-sonnet) |
| Backend | Python 3.11, FastAPI |
| Frontend | React 18, Monaco Editor (diff view) |
| VS Code Extension | TypeScript, VS Code Extension API |

---

## Getting Started

### Web App

```bash
git clone https://github.com/mlakshmisunekha/llm-sql-debugger.git
cd llm-sql-debugger
cp .env.example .env          # add your ANTHROPIC_API_KEY
pip install -r requirements.txt
uvicorn src.main:app --reload
# Frontend:
cd web && npm install && npm start
```

### VS Code Extension

```bash
cd extension
npm install
npm run compile
# Press F5 in VS Code to launch Extension Development Host
```

Or install from the VS Code Marketplace (coming soon).

---

## Project Structure

```
llm-sql-debugger/
├── src/
│   ├── main.py              # FastAPI app
│   ├── debugger.py          # Core Claude API integration + prompt
│   ├── diff_utils.py        # Generate query diffs
│   └── models.py            # Request/response schemas
├── web/
│   └── src/
│       ├── App.jsx
│       └── components/
│           ├── QueryInput.jsx
│           ├── DiffViewer.jsx
│           └── HistoryPanel.jsx
├── extension/
│   ├── src/extension.ts     # VS Code extension entrypoint
│   └── package.json
├── requirements.txt
├── .env.example
└── README.md
```

---

## Environment Variables

```env
ANTHROPIC_API_KEY=
```

---

## Author

**Lakshmi Sunekha Matlaparthi** · [github.com/mlakshmisunekha](https://github.com/mlakshmisunekha)
