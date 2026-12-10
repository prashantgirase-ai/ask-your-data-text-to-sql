"""Question -> SQL with schema-aware prompting and a self-repair loop."""
import os
import re
import sqlite3

SCHEMA_NOTES = """Database: SQLite star schema.
dim_product(product_id PK, product_name, category, unit_price)
dim_customer(customer_id PK, customer_name, city, segment)
dim_date(date_id PK [YYYYMMDD int], full_date TEXT 'YYYY-MM-DD', year, quarter, month, month_name)
fact_sales(sale_id PK, date_id FK->dim_date, product_id FK->dim_product, customer_id FK->dim_customer, quantity, discount, revenue)
Definitions: 'revenue' = SUM(fact_sales.revenue). Data covers 2024-01-01 to 2026-11-30. Categories: Electronics, Furniture, Clothing, Grocery."""

FEW_SHOT = """Q: Top 3 cities by revenue in 2025
SQL: SELECT c.city, ROUND(SUM(f.revenue),2) AS revenue FROM fact_sales f JOIN dim_customer c ON f.customer_id=c.customer_id JOIN dim_date d ON f.date_id=d.date_id WHERE d.year=2025 GROUP BY c.city ORDER BY revenue DESC LIMIT 3
Q: Monthly revenue trend for 2026
SQL: SELECT d.month, ROUND(SUM(f.revenue),2) AS revenue FROM fact_sales f JOIN dim_date d ON f.date_id=d.date_id WHERE d.year=2026 GROUP BY d.month ORDER BY d.month"""

SYSTEM = f"""You translate business questions into ONE SQLite SELECT query.
{SCHEMA_NOTES}
Rules: output only SQL, no markdown, no explanation. Use only the tables and columns above. Always use explicit JOINs.
Examples:
{FEW_SHOT}"""


def _call(messages):
    import anthropic
    client = anthropic.Anthropic()
    r = client.messages.create(model=os.getenv("LLM_MODEL", "claude-sonnet-5-5"), max_tokens=500,
                               system=SYSTEM, messages=messages)
    return r.content[0].text


def clean(text: str) -> str:
    text = re.sub(r"```(?:sql)?", "", text).strip()
    text = re.sub(r"^SQL:\s*", "", text, flags=re.I)
    return text.strip()


def generate_sql(question: str, run, max_retries: int = 2):
    """`run(sql)` executes validated SQL and returns a DataFrame or raises. Returns (sql, df, attempts)."""
    messages = [{"role": "user", "content": question}]
    last_err = None
    for attempt in range(max_retries + 1):
        sql = clean(_call(messages))
        try:
            return sql, run(sql), attempt + 1
        except Exception as e:           # SQL error or guard rejection -> show the error to the model and retry
            last_err = e
            messages += [{"role": "assistant", "content": sql},
                         {"role": "user", "content": f"That failed with: {e}. Return a corrected SQL query only."}]
    raise RuntimeError(f"Could not produce working SQL: {last_err}")


def summarize(question: str, df) -> str:
    import anthropic
    client = anthropic.Anthropic()
    prompt = (f"Question: {question}\nResult (first rows):\n{df.head(15).to_string(index=False)}\n"
              "Write a 2-sentence insight for a business user. Use only numbers shown above.")
    r = client.messages.create(model=os.getenv("LLM_MODEL", "claude-sonnet-5-5"), max_tokens=200,
                               messages=[{"role": "user", "content": prompt}])
    return r.content[0].text
