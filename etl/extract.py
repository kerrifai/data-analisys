import pandas as pd

from . import config


def extract_customers() -> pd.DataFrame:
    print("[EXTRACT] Leyendo customers...")
    df = pd.read_csv(config.CUSTOMERS_FILE)
    return df


def extract_products() -> pd.DataFrame:
    print("[EXTRACT] Leyendo products...")
    df = pd.read_csv(config.PRODUCTS_FILE)
    return df


def extract_sales() -> pd.DataFrame:
    print("[EXTRACT] Leyendo sales...")
    df = pd.read_csv(config.SALES_FILE)
    return df


def extract_all():
    customers = extract_customers()
    products = extract_products()
    sales = extract_sales()
    return customers, products, sales
