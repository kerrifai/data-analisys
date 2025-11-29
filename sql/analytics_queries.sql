-- 1. Ventas mensuales con crecimiento vs mes anterior (CTE + window)
WITH sales_by_month AS (
    SELECT
        d.year,
        d.year_month,
        SUM(f.net_amount) AS total_net
    FROM fact_sales f
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY d.year, d.year_month
    ORDER BY d.year, d.year_month
)
SELECT
    year,
    year_month,
    total_net,
    LAG(total_net) OVER (ORDER BY year, year_month) AS prev_month_net,
    CASE
        WHEN LAG(total_net) OVER (ORDER BY year, year_month) IS NULL THEN NULL
        ELSE ROUND(
            (total_net - LAG(total_net) OVER (ORDER BY year, year_month))
            / NULLIF(LAG(total_net) OVER (ORDER BY year, year_month), 0) * 100,
            2
        )
    END AS growth_pct
FROM sales_by_month;


-- 2. Top 10 clientes por margen total (window + ranking)
SELECT
    c.customer_code,
    c.customer_name,
    c.country,
    c.segment,
    SUM(f.net_amount) AS total_net,
    SUM(f.margin) AS total_margin,
    RANK() OVER (ORDER BY SUM(f.margin) DESC) AS margin_rank
FROM fact_sales f
JOIN dim_customer c ON c.customer_key = f.customer_key
GROUP BY c.customer_code, c.customer_name, c.country, c.segment
ORDER BY total_margin DESC
LIMIT 10;


-- 3. Segmentación ABC de clientes basada en ventas
WITH customer_sales AS (
    SELECT
        c.customer_key,
        c.customer_code,
        c.customer_name,
        SUM(f.net_amount) AS total_net
    FROM fact_sales f
    JOIN dim_customer c ON c.customer_key = f.customer_key
    GROUP BY c.customer_key, c.customer_code, c.customer_name
),
ordered AS (
    SELECT
        customer_key,
        customer_code,
        customer_name,
        total_net,
        SUM(total_net) OVER () AS grand_total,
        SUM(total_net) OVER (ORDER BY total_net DESC) AS running_total
    FROM customer_sales
),
with_pct AS (
    SELECT
        customer_key,
        customer_code,
        customer_name,
        total_net,
        running_total,
        grand_total,
        ROUND(running_total / grand_total * 100, 2) AS cum_pct
    FROM ordered
)
SELECT
    customer_key,
    customer_code,
    customer_name,
    total_net,
    cum_pct,
    CASE
        WHEN cum_pct <= 80 THEN 'A'
        WHEN cum_pct <= 95 THEN 'B'
        ELSE 'C'
    END AS segment_abc
FROM with_pct
ORDER BY total_net DESC;


-- 4. Productos con baja rotación (ventas bajas y margen bajo)
SELECT
    p.product_sku,
    p.product_name,
    p.category,
    p.subcategory,
    SUM(f.qty) AS total_qty,
    SUM(f.net_amount) AS total_net,
    SUM(f.margin) AS total_margin
FROM fact_sales f
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY p.product_sku, p.product_name, p.category, p.subcategory
HAVING SUM(f.qty) < 50
   AND SUM(f.margin) < 1000
ORDER BY total_qty ASC, total_margin ASC;


-- 5. Clientes inactivos en los últimos 90 días
WITH last_sale AS (
    SELECT
        c.customer_key,
        c.customer_code,
        c.customer_name,
        MAX(f.sale_date) AS last_sale_date
    FROM fact_sales f
    JOIN dim_customer c ON c.customer_key = f.customer_key
    GROUP BY c.customer_key, c.customer_code, c.customer_name
)
SELECT
    customer_code,
    customer_name,
    last_sale_date
FROM last_sale
WHERE last_sale_date < CURRENT_DATE - INTERVAL '90 days'
ORDER BY last_sale_date;
