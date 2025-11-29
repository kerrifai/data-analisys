import pandas as pd
from datetime import datetime


# ---------------------- CLIENTES ---------------------- #


def _clean_customers(customers: pd.DataFrame) -> pd.DataFrame:
    """
    Limpia y normaliza la dimensión de clientes.
    Devuelve columnas en snake_case para encajar con dim_customer:
    - customer_key
    - customer_code
    - customer_name
    - country
    - city
    - segment
    - active
    """
    df = customers.copy()

    # Renombrar columnas a snake_case para que coincidan con la tabla SQL
    df = df.rename(
        columns={
            "CustomerCode": "customer_code",
            "CustomerName": "customer_name",
            "Country": "country",
            "City": "city",
            "Segment": "segment",
            "Active": "active",
        }
    )

    # Limpieza básica
    df["customer_code"] = df["customer_code"].astype(str).str.strip()
    df["customer_name"] = df["customer_name"].astype(str).str.strip()
    df["country"] = df["country"].astype(str).str.strip()
    df["city"] = df["city"].astype(str).str.strip()
    df["segment"] = df["segment"].astype(str).str.strip()
    df["active"] = df["active"].astype(bool)

    # Elimina duplicados por código de cliente
    df = df.drop_duplicates(subset=["customer_code"])

    # Genera clave surrogate
    df = df.reset_index(drop=True)
    df.insert(0, "customer_key", df.index + 1)

    # Orden consistente con la tabla SQL
    df = df[
        [
            "customer_key",
            "customer_code",
            "customer_name",
            "country",
            "city",
            "segment",
            "active",
        ]
    ]

    return df


# ---------------------- PRODUCTOS ---------------------- #


def _clean_products(products: pd.DataFrame) -> pd.DataFrame:
    """
    Limpia y normaliza la dimensión de productos.
    Devuelve columnas en snake_case para encajar con dim_product:
    - product_key
    - product_sku
    - product_name
    - category
    - subcategory
    - unit_price
    """
    df = products.copy()

    df = df.rename(
        columns={
            "ProductSKU": "product_sku",
            "ProductName": "product_name",
            "Category": "category",
            "SubCategory": "subcategory",
            "UnitPrice": "unit_price",
        }
    )

    df["product_sku"] = df["product_sku"].astype(str).str.strip()
    df["product_name"] = df["product_name"].astype(str).str.strip()
    df["category"] = df["category"].astype(str).str.strip()
    df["subcategory"] = df["subcategory"].astype(str).str.strip()
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0)

    df = df.drop_duplicates(subset=["product_sku"])

    df = df.reset_index(drop=True)
    df.insert(0, "product_key", df.index + 1)

    df = df[
        [
            "product_key",
            "product_sku",
            "product_name",
            "category",
            "subcategory",
            "unit_price",
        ]
    ]

    return df


# ---------------------- VENTAS (LIMPIEZA BASE) ---------------------- #


def _clean_sales(sales: pd.DataFrame) -> pd.DataFrame:
    """
    Limpieza básica de la tabla de ventas original (hecha para el modelo dimensional).
    Aún mantiene los nombres originales (SaleDate, CustomerCode, ProductSKU, etc.).
    """
    df = sales.copy()

    # Parseo de fecha
    df["SaleDate"] = pd.to_datetime(df["SaleDate"], errors="coerce")

    # Limpieza de claves
    df["CustomerCode"] = df["CustomerCode"].astype(str).str.strip()
    df["ProductSKU"] = df["ProductSKU"].astype(str).str.strip()

    # Numéricos
    df["Qty"] = pd.to_numeric(df["Qty"], errors="coerce").fillna(0).astype(int)
    df["NetAmount"] = pd.to_numeric(df["NetAmount"], errors="coerce").fillna(0.0)
    df["Discount"] = pd.to_numeric(df["Discount"], errors="coerce").fillna(0.0)

    # Elimina filas con fecha nula
    df = df.dropna(subset=["SaleDate"])

    return df


# ---------------------- DIM_DATE ---------------------- #


def build_dim_date(sales_clean: pd.DataFrame) -> pd.DataFrame:
    """
    Construye la dimensión de fechas a partir de las fechas presentes en ventas.
    Coincide con dim_date de SQL:
    - date_key (YYYYMMDD)
    - date
    - year
    - quarter
    - month
    - month_name
    - day
    - year_month
    """
    dates = pd.to_datetime(sales_clean["SaleDate"].dt.date.unique())
    dim_date = pd.DataFrame({"date": dates})

    dim_date["year"] = dim_date["date"].dt.year
    dim_date["quarter"] = dim_date["date"].dt.quarter
    dim_date["month"] = dim_date["date"].dt.month
    dim_date["month_name"] = dim_date["date"].dt.month_name()
    dim_date["day"] = dim_date["date"].dt.day
    dim_date["year_month"] = dim_date["date"].dt.to_period("M").astype(str)

    dim_date["date_key"] = (
        dim_date["year"] * 10000 + dim_date["month"] * 100 + dim_date["day"]
    )

    dim_date = dim_date.sort_values("date")
    dim_date = dim_date[
        [
            "date_key",
            "date",
            "year",
            "quarter",
            "month",
            "month_name",
            "day",
            "year_month",
        ]
    ]

    return dim_date


def build_fact_sales(
    customers_dim: pd.DataFrame,
    products_dim: pd.DataFrame,
    date_dim: pd.DataFrame,
    sales_clean: pd.DataFrame,
) -> pd.DataFrame:
    """
    Construye la tabla de hechos enlazando a las dimensiones con claves surrogate.
    Devuelve columnas en snake_case para encajar con fact_sales:
    - date_key
    - customer_key
    - product_key
    - sale_date
    - customer_code
    - product_sku
    - qty
    - unit_price
    - net_amount
    - gross_amount
    - discount
    - discount_pct
    - estimated_unit_cost
    - estimated_cost_total
    - margin
    - margin_pct
    - load_timestamp
    """
    df = sales_clean.copy()

    # Crear columnas snake_case sin tocar todavía las originales
    df["customer_code"] = df["CustomerCode"]
    df["product_sku"] = df["ProductSKU"]

    # Mapas de claves
    customer_map = (
        customers_dim.set_index("customer_code")["customer_key"].to_dict()
    )
    product_map = (
        products_dim.set_index("product_sku")["product_key"].to_dict()
    )
    date_map = (
        date_dim.set_index(date_dim["date"].dt.date)["date_key"].to_dict()
    )

    # Claves surrogate
    df["date_key"] = df["SaleDate"].dt.date.map(date_map)
    df["customer_key"] = df["customer_code"].map(customer_map)
    df["product_key"] = df["product_sku"].map(product_map)

    # Enlaza precio unitario desde productos usando product_sku (única columna)
    prod_price = products_dim[["product_sku", "unit_price"]]
    df = df.merge(
        prod_price,
        on="product_sku",
        how="left",
    )

    # Importe bruto = neto + descuento
    df["GrossAmount"] = df["NetAmount"] + df["Discount"]

    # % Descuento
    df["DiscountPct"] = df.apply(
        lambda row: (row["Discount"] / row["GrossAmount"] * 100)
        if row["GrossAmount"] > 0
        else 0.0,
        axis=1,
    )

    # Coste estimado (ejemplo: 70% del PVP)
    df["EstimatedUnitCost"] = df["unit_price"] * 0.7

    # Margen = Ingreso neto - coste estimado
    df["EstimatedCostTotal"] = df["EstimatedUnitCost"] * df["Qty"]
    df["Margin"] = df["NetAmount"] - df["EstimatedCostTotal"]

    df["MarginPct"] = df.apply(
        lambda row: (row["Margin"] / row["NetAmount"] * 100)
        if row["NetAmount"] > 0
        else 0.0,
        axis=1,
    )

    # Marca temporal de carga
    df["LoadTimestamp"] = datetime.utcnow()

    # Elimina filas sin claves (datos huérfanos)
    df = df.dropna(subset=["date_key", "customer_key", "product_key"])

    # Renombrar NUMÉRICOS y fecha a snake_case (ojo: ya tenemos customer_code y product_sku bien)
    df = df.rename(
        columns={
            "SaleDate": "sale_date",
            "Qty": "qty",
            "NetAmount": "net_amount",
            "GrossAmount": "gross_amount",
            "Discount": "discount",
            "DiscountPct": "discount_pct",
            "EstimatedUnitCost": "estimated_unit_cost",
            "EstimatedCostTotal": "estimated_cost_total",
            "Margin": "margin",
            "MarginPct": "margin_pct",
            "LoadTimestamp": "load_timestamp",
        }
    )

    fact_cols = [
        "date_key",
        "customer_key",
        "product_key",
        "sale_date",
        "customer_code",
        "product_sku",
        "qty",
        "unit_price",
        "net_amount",
        "gross_amount",
        "discount",
        "discount_pct",
        "estimated_unit_cost",
        "estimated_cost_total",
        "margin",
        "margin_pct",
        "load_timestamp",
    ]

    df = df[fact_cols]

    return df

# ---------------------- PUNTO DE ENTRADA ---------------------- #


def transform_all(customers, products, sales):
    """
    Punto de entrada de transformación:
    devuelve dim_customer, dim_product, dim_date y fact_sales,
    todos con nombres de columnas compatibles con el esquema SQL.
    """
    customers_clean = _clean_customers(customers)
    products_clean = _clean_products(products)
    sales_clean = _clean_sales(sales)

    dim_date = build_dim_date(sales_clean)
    fact_sales = build_fact_sales(
        customers_dim=customers_clean,
        products_dim=products_clean,
        date_dim=dim_date,
        sales_clean=sales_clean,
    )

    return customers_clean, products_clean, dim_date, fact_sales
