import os
from pathlib import Path

# /app dentro del contenedor
BASE_DIR = Path(__file__).resolve().parent.parent

# Usamos data_raw en lugar de data/raw
DATA_DIR = BASE_DIR / "data_raw"
RAW_DIR = DATA_DIR           # <- Ojo aquí, ya es la carpeta con CSV
STAGING_DIR = BASE_DIR / "data_staging"   # o lo que quieras
EXPORT_DIR = BASE_DIR / "export"

CUSTOMERS_CSV = RAW_DIR / "customers.csv"
PRODUCTS_CSV = RAW_DIR / "products.csv"
SALES_CSV = RAW_DIR / "sales.csv"

# Alias viejos
CUSTOMERS_FILE = CUSTOMERS_CSV
PRODUCTS_FILE = PRODUCTS_CSV
SALES_FILE = SALES_CSV


# Nombres de tablas
TABLE_DIM_CUSTOMER = "dim_customer"
TABLE_DIM_PRODUCT = "dim_product"
TABLE_DIM_DATE = "dim_date"
TABLE_FACT_SALES = "fact_sales"

# Config BBDD (se rellenan con variables de entorno del docker-compose)
DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "bi_warehouse")
DB_USER = os.getenv("POSTGRES_USER", "bi_user")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "bi_password")


def get_db_url() -> str:
    """Devuelve la URL de conexión SQLAlchemy."""
    return f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
