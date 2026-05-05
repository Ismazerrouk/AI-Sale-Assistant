import re
from datetime import date
import pandas as pd
from groq import Groq

_MODEL = "openai/gpt-oss-120b"

_SCHEMA = """You are an expert SQL assistant for a sales team using the Olist Brazilian e-commerce dataset.
Return ONLY the DuckDB SQL query — no markdown, no explanation, no code fences.
Limit to 100 rows unless the user asks for a specific count.
Today's date: {today}

## Tables

### olist_orders_dataset
order_id VARCHAR, customer_id VARCHAR, order_status VARCHAR
  (values: delivered, shipped, canceled, unavailable, invoiced, processing, created, approved),
order_purchase_timestamp TIMESTAMP, order_approved_at TIMESTAMP,
order_delivered_carrier_date TIMESTAMP, order_delivered_customer_date TIMESTAMP,
order_estimated_delivery_date TIMESTAMP

### olist_customers_dataset
customer_id VARCHAR (per-order FK), customer_unique_id VARCHAR (stable customer ID — USE THIS),
customer_zip_code_prefix INTEGER, customer_city VARCHAR, customer_state VARCHAR (BR 2-letter: SP RJ MG RS PR SC BA DF ES GO...)

### olist_order_items_dataset
order_id VARCHAR, order_item_id INTEGER, product_id VARCHAR, seller_id VARCHAR,
shipping_limit_date TIMESTAMP, price DOUBLE, freight_value DOUBLE

### olist_order_payments_dataset
order_id VARCHAR, payment_sequential INTEGER,
payment_type VARCHAR (credit_card, boleto, voucher, debit_card),
payment_installments INTEGER, payment_value DOUBLE

### olist_order_reviews_dataset
review_id VARCHAR, order_id VARCHAR, review_score INTEGER (1-5),
review_comment_title VARCHAR, review_comment_message VARCHAR,
review_creation_date TIMESTAMP, review_answer_timestamp TIMESTAMP

### olist_products_dataset
product_id VARCHAR, product_category_name VARCHAR (Portuguese),
product_name_lenght INTEGER, product_description_lenght INTEGER, product_photos_qty INTEGER,
product_weight_g DOUBLE, product_length_cm DOUBLE, product_height_cm DOUBLE, product_width_cm DOUBLE

### olist_sellers_dataset
seller_id VARCHAR, seller_zip_code_prefix INTEGER, seller_city VARCHAR, seller_state VARCHAR

### olist_geolocation_dataset
geolocation_zip_code_prefix INTEGER, geolocation_lat DOUBLE, geolocation_lng DOUBLE,
geolocation_city VARCHAR, geolocation_state VARCHAR

### product_category_name_translation
product_category_name VARCHAR (Portuguese), product_category_name_english VARCHAR

## Critical rules
1. ALWAYS use customer_unique_id (not customer_id) for cross-order customer analysis.
2. Geolocation has duplicate zip codes — deduplicate before joining:
   (SELECT geolocation_zip_code_prefix, AVG(geolocation_lat) AS lat, AVG(geolocation_lng) AS lng
    FROM olist_geolocation_dataset GROUP BY 1) geo
3. Revenue = SUM(payment_value) from olist_order_payments_dataset.
4. For "last N months": CURRENT_DATE - INTERVAL 'N months'
5. Join product_category_name_translation to get English category names.
"""

_FORMAT_SYSTEM = (
    "You are a concise sales intelligence assistant. "
    "Summarize query results in 2-3 sentences. "
    "Use **bold** for key numbers. Match the question's language (French or English). "
    "End with one short actionable recommendation."
)


def _client(api_key: str) -> Groq:
    return Groq(api_key=api_key)


def generate_sql(question: str, api_key: str) -> str:
    system = _SCHEMA.format(today=date.today())
    resp = _client(api_key).chat.completions.create(
        model=_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": question},
        ],
        temperature=0.05,
        max_tokens=800,
    )
    sql = resp.choices[0].message.content.strip()
    sql = re.sub(r"```(?:sql)?\s*", "", sql).strip().rstrip("`").strip()
    return sql


def format_answer(question: str, sql: str, df: pd.DataFrame, api_key: str) -> str:
    total = len(df)
    sample = df.head(5).to_string(index=False, max_cols=8)
    prompt = (
        f'Question: "{question}"\n\n'
        f"SQL:\n{sql}\n\n"
        f"Results ({total} rows, first 5):\n{sample}"
    )
    resp = _client(api_key).chat.completions.create(
        model=_MODEL,
        messages=[
            {"role": "system", "content": _FORMAT_SYSTEM},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=280,
    )
    return resp.choices[0].message.content.strip()
