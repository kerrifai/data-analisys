-- Crear esquema de Data Mart para Cortizo DataHub

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key     INTEGER PRIMARY KEY,
    customer_code    VARCHAR(50) NOT NULL,
    customer_name    VARCHAR(255) NOT NULL,
    country          VARCHAR(100),
    city             VARCHAR(100),
    segment          VARCHAR(100),
    active           BOOLEAN
);

CREATE TABLE IF NOT EXISTS dim_product (
    product_key      INTEGER PRIMARY KEY,
    product_sku      VARCHAR(50) NOT NULL,
    product_name     VARCHAR(255) NOT NULL,
    category         VARCHAR(100),
    subcategory      VARCHAR(100),
    unit_price       NUMERIC(12, 2)
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key         INTEGER PRIMARY KEY, -- YYYYMMDD
    date             DATE NOT NULL,
    year             INTEGER NOT NULL,
    quarter          INTEGER NOT NULL,
    month            INTEGER NOT NULL,
    month_name       VARCHAR(20),
    day              INTEGER NOT NULL,
    year_month       VARCHAR(7) -- YYYY-MM
);

CREATE TABLE IF NOT EXISTS fact_sales (
    fact_id              BIGSERIAL PRIMARY KEY,
    date_key             INTEGER NOT NULL REFERENCES dim_date(date_key),
    customer_key         INTEGER NOT NULL REFERENCES dim_customer(customer_key),
    product_key          INTEGER NOT NULL REFERENCES dim_product(product_key),

    sale_date            TIMESTAMP NOT NULL,
    customer_code        VARCHAR(50) NOT NULL,
    product_sku          VARCHAR(50) NOT NULL,

    qty                  INTEGER NOT NULL,
    unit_price           NUMERIC(12, 2),
    net_amount           NUMERIC(14, 2),
    gross_amount         NUMERIC(14, 2),
    discount             NUMERIC(14, 2),
    discount_pct         NUMERIC(5, 2),

    estimated_unit_cost  NUMERIC(12, 2),
    estimated_cost_total NUMERIC(14, 2),
    margin               NUMERIC(14, 2),
    margin_pct           NUMERIC(5, 2),

    load_timestamp       TIMESTAMP NOT NULL
);

-- Índices recomendados para análisis

CREATE INDEX IF NOT EXISTS idx_fact_sales_date_key
    ON fact_sales(date_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_customer_key
    ON fact_sales(customer_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_product_key
    ON fact_sales(product_key);

CREATE INDEX IF NOT EXISTS idx_fact_sales_year_month
    ON dim_date(year_month);
