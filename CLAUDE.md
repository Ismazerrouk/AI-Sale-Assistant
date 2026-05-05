# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Goal

AI-powered sales assistant ("Sales Copilot") that lets sales reps query the Olist Brazilian E-commerce dataset in natural language to surface leads, customer segments, and actionable insights.

Users type questions like:
- *"Donne-moi les clients de São Paulo sans achat depuis 6 mois"*
- *"Quels vendeurs ont plus de 10 annulations ce trimestre ?"*
- *"Top 20 clients par panier moyen dans la catégorie électronique"*

The app translates these to SQL via Groq LLM, executes against DuckDB, and returns a formatted answer with optional Plotly chart.

## Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| LLM (free) | Groq API — `llama-3.3-70b-versatile` |
| Query engine | DuckDB (queries CSV files directly) |
| Visualization | Plotly Express |
| Data | Olist Brazilian E-commerce (Kaggle) |

## Python Environment

Always use `/Library/Frameworks/Python.framework/Versions/3.13/bin/python3` — the system python3 at `/Applications/Xcode.app/...` is 3.9 and lacks the required packages.

```bash
# Run the app
/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 -m streamlit run app.py

# Install a package
/Library/Frameworks/Python.framework/Versions/3.13/bin/pip3 install <package>
```

## Data

The dataset lives in the Kaggle cache — load it at runtime via:

```python
import kagglehub
DATA_PATH = kagglehub.dataset_download('olistbr/brazilian-ecommerce')
# -> /Users/ismaelzerrouk/.cache/kagglehub/datasets/olistbr/brazilian-ecommerce/versions/2
```

**Tables and row counts:**

| File | Rows | Key columns |
|---|---|---|
| `olist_orders_dataset.csv` | 99 441 | order_id, customer_id, order_status, timestamps |
| `olist_customers_dataset.csv` | 99 441 | customer_id, customer_unique_id, city, state |
| `olist_order_items_dataset.csv` | 112 650 | order_id, product_id, seller_id, price, freight_value |
| `olist_order_payments_dataset.csv` | 103 886 | order_id, payment_type, payment_installments, payment_value |
| `olist_order_reviews_dataset.csv` | 99 224 | order_id, review_score, review_comment_message |
| `olist_products_dataset.csv` | 32 951 | product_id, product_category_name, dimensions/weight |
| `olist_sellers_dataset.csv` | 3 095 | seller_id, city, state |
| `olist_geolocation_dataset.csv` | 1 000 163 | zip_code_prefix, lat, lng |
| `product_category_name_translation.csv` | 71 | product_category_name → english |

## Architecture

```
app.py                  ← Streamlit entrypoint, chat loop
├── db.py               ← DuckDB connection, registers all CSV tables at startup
├── llm.py              ← Groq client, text-to-SQL prompt, response formatting
├── charts.py           ← Plotly auto-chart logic (bar, map, scatter by result shape)
└── prompts/
    └── system.txt      ← System prompt with full schema context for the LLM
```

**Core flow:**
1. User message → `llm.py` generates SQL (with schema context in system prompt)
2. SQL → `db.py` executes on DuckDB → DataFrame
3. DataFrame → `llm.py` formats a human-readable sales answer
4. If result has geo/numeric columns → `charts.py` renders a Plotly chart
5. Everything displayed in the Streamlit chat thread

## LLM / SQL Design Constraints

- The system prompt must include the **full schema** (table names + column names + types) so the model never hallucinates column names.
- Always join `olist_customers_dataset` on `customer_unique_id` (not `customer_id`) for cross-order customer analysis — `customer_id` is per-order.
- `olist_geolocation_dataset` has duplicate zip codes; deduplicate with `GROUP BY zip_code_prefix, FIRST(lat), FIRST(lng)` before joining.
- Groq env var: `GROQ_API_KEY` (free account at console.groq.com).

## Key Business Metrics (reference)

- Period: Sept 2016 → Oct 2018
- GMV: R$ 16 M | Avg order: R$ 161
- Top states: SP (42%), RJ (13%), MG (12%)
- Top categories by revenue: health_beauty, watches_gifts, bed_bath_table
- Review average: 4.09/5 — 11 400 one-star reviews worth analyzing
