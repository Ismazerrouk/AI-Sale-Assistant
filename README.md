# ⚡ Sales Copilot — AI Sales Assistant

> Ask your sales data anything. In French or English. Get SQL, results, and insights in seconds.

**Sales Copilot** is an AI-powered assistant that lets sales reps query the [Olist Brazilian E-commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) in natural language. Type a question → the LLM generates SQL → DuckDB executes it → you get a formatted answer, a chart, and export options.

---

## Screenshots

### Welcome screen
![Welcome screen](screenshots/welcome.png)

### Lead scoring — Top 20 customers by average basket (São Paulo)
![Top 20 clients SP](screenshots/query-leads.png)

### Revenue by product category
![Revenue by category](screenshots/query-categories.png)

### Churn detection — Customers inactive for 6+ months
![Churn detection](screenshots/query-churn.png)

### Generated SQL — fully visible and copyable
![SQL view](screenshots/query-sql.png)

---

## Features

- **Natural language → SQL** — ask in French or English, the LLM writes the DuckDB query
- **Instant results** — DuckDB queries 100k+ rows in milliseconds directly on CSV files
- **Auto-charts** — bar, line, or map chart auto-selected based on result shape
- **Export CSV** — one click to download any result as a lead list
- **Save segments** — pin a result set for later use
- **Sidebar categories** — quick-access queries: leads, churn, top sellers, cancellations, geo, categories
- **Conversation history** — recent queries saved in the sidebar

---

## Example queries

```
Top 20 clients de São Paulo par panier moyen ?
Quels clients n'ont pas commandé depuis 6 mois ?
Chiffre d'affaires par catégorie produit en anglais ?
Quels vendeurs ont le plus de commandes annulées ?
Top 10 états brésiliens par chiffre d'affaires total ?
```

---

## Tech stack

| Layer | Technology |
|---|---|
| UI | [Streamlit](https://streamlit.io) |
| LLM | [Groq API](https://groq.com) — `openai/gpt-oss-120b` |
| Query engine | [DuckDB](https://duckdb.org) — queries CSV files directly |
| Visualization | [Plotly Express](https://plotly.com/python/plotly-express/) |
| Data | [Olist Brazilian E-commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) |

---

## Dataset

Covers **Sept 2016 → Oct 2018** across 9 tables:

| Table | Rows |
|---|---|
| Orders | 99 441 |
| Customers | 99 441 |
| Order items | 112 650 |
| Payments | 103 886 |
| Reviews | 99 224 |
| Products | 32 951 |
| Sellers | 3 095 |

**GMV:** R$ 16M &nbsp;·&nbsp; **Avg order:** R$ 161 &nbsp;·&nbsp; **Top states:** SP (42%), RJ (13%), MG (12%)

---

## Getting started

### 1. Clone

```bash
git clone https://github.com/Ismazerrouk/AI-Sale-Assistant.git
cd AI-Sale-Assistant
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

Requires **Python 3.11+**

### 3. Get a free Groq API key

Create a free account at [console.groq.com](https://console.groq.com) → API Keys → Create key.

### 4. Run

```bash
GROQ_API_KEY=gsk_... streamlit run app.py
```

Or leave `GROQ_API_KEY` unset — the app shows a login screen to enter it directly.

The Olist dataset is downloaded automatically on first launch via `kagglehub`.

---

## Project structure

```
app.py              ← Streamlit entrypoint — chat loop, UI, session state
db.py               ← DuckDB connection, registers all CSV tables as views
llm.py              ← Groq client, text-to-SQL + response formatting
charts.py           ← Plotly auto-chart (bar / line / map) by result shape
.streamlit/
  config.toml       ← Light theme (paper white + yellow accent)
```

---

## How it works

```
User question  →  Groq LLM (text-to-SQL)  →  DuckDB (execute on CSVs)
                                                        │
                              Groq LLM (format insight) ←
                                                        │
                     Streamlit: answer + table + chart + actions
```

---

## License

MIT
