import os
import pandas as pd
from sqlalchemy import text

EXPORT_DIR = "export/powerbi"

def ensure_export_dir():
    os.makedirs(EXPORT_DIR, exist_ok=True)

def query_to_csv(engine, sql, filename):
    """Ejecuta una consulta SQL y la guarda en CSV."""
    ensure_export_dir()
    # 👉 aquí el cambio: usamos la query como string normal
    df = pd.read_sql(sql, con=engine)
    output_path = os.path.join(EXPORT_DIR, filename)
    df.to_csv(output_path, index=False)
    print(f"[REPORT] Exportado: {output_path}")

def generate_reports(engine):
    print("[REPORT] Generando informes...")

    # 1. Ventas mensuales + crecimiento %
    sql_monthly_growth = """
        WITH monthly AS (
            SELECT
                d.year,
                d.month,
                SUM(f.net_amount) AS monthly_sales,
                LAG(SUM(f.net_amount)) OVER (ORDER BY d.year, d.month) AS prev_month
            FROM fact_sales f
            JOIN dim_date d USING(date_key)
            GROUP BY d.year, d.month
            ORDER BY d.year, d.month
        )
        SELECT *,
               ROUND(((monthly_sales - prev_month) / NULLIF(prev_month, 0) * 100)::numeric, 2) AS growth_pct


        FROM monthly;
    """
    query_to_csv(engine, sql_monthly_growth, "monthly_growth.csv")

    # 2. Ventas por categoría de producto
    sql_category = """
        SELECT
            p.category,
            SUM(f.net_amount) AS total_sales,
            SUM(f.qty) AS units
        FROM fact_sales f
        JOIN dim_product p USING(product_key)
        GROUP BY p.category
        ORDER BY total_sales DESC;
    """
    query_to_csv(engine, sql_category, "product_category_sales.csv")

    # 3. Ventas por mes (año-mes)
    sql_revenue_month = """
        SELECT
            d.year_month,
            SUM(f.net_amount) AS revenue
        FROM fact_sales f
        JOIN dim_date d USING(date_key)
        GROUP BY d.year_month
        ORDER BY d.year_month;
    """
    query_to_csv(engine, sql_revenue_month, "revenue_by_month.csv")

    # 4. Ventas por segmento de cliente
    sql_segment = """
        SELECT
            c.segment,
            SUM(f.net_amount) AS revenue,
            COUNT(DISTINCT f.customer_key) AS customers
        FROM fact_sales f
        JOIN dim_customer c USING(customer_key)
        GROUP BY c.segment
        ORDER BY revenue DESC;
    """
    query_to_csv(engine, sql_segment, "segment_sales.csv")

    # 5. TOP 20 clientes por ventas
    sql_top_customers = """
        SELECT
            c.customer_name,
            SUM(f.net_amount) AS total_sales,
            SUM(f.margin) AS total_margin
        FROM fact_sales f
        JOIN dim_customer c USING(customer_key)
        GROUP BY c.customer_name
        ORDER BY total_sales DESC
        LIMIT 20;
    """
    query_to_csv(engine, sql_top_customers, "top_customers.csv")

    print("[REPORT] Informes generados correctamente.")
