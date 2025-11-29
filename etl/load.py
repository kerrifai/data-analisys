import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import ProgrammingError

from . import config


def get_engine():
    db_url = config.get_db_url()
    print(f"[LOAD] Conectando a la base de datos: {db_url}")
    engine = create_engine(db_url)
    return engine


def truncate_datamart_tables(engine):
    from sqlalchemy import text
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE fact_sales RESTART IDENTITY CASCADE;"))
        print("[LOAD] Tabla fact_sales truncada correctamente.")

def load_dimension(engine, df, table_name):
    """Sobrescribe una dimensión sin dropear la tabla (solo TRUNCATE + INSERT)."""
    with engine.begin() as conn:
        try:
            # Vaciar la dimensión (y de paso fact_sales si tiene FK, por el CASCADE)
            conn.execute(
                text(f"TRUNCATE TABLE {table_name} RESTART IDENTITY CASCADE;")
            )
            print(f"[LOAD] Tabla {table_name} truncada correctamente.")
        except ProgrammingError as e:
            print(f"[LOAD] Error truncando {table_name}: {e}")
            raise

    # Volver a insertar los registros de la dimensión
    df.to_sql(table_name, engine, if_exists="append", index=False)
    print(f"[LOAD] Tabla {table_name} cargada ({len(df)} filas).")

def load_fact(engine, df: pd.DataFrame, table_name: str):
    df.to_sql(table_name, engine, if_exists="replace", index=False)
    print(f"[LOAD] Tabla de hechos {table_name} cargada ({len(df)} filas).")


def load_all(dim_customer, dim_product, dim_date, fact_sales):
    print("[LOAD] Obteniendo engine de base de datos...")
    engine = get_engine()

    truncate_datamart_tables(engine)

    print("[LOAD] Cargando dimensiones...")
    load_dimension(engine, dim_customer, config.TABLE_DIM_CUSTOMER)
    load_dimension(engine, dim_product, config.TABLE_DIM_PRODUCT)
    load_dimension(engine, dim_date, config.TABLE_DIM_DATE)

    print("[LOAD] Cargando tabla de hechos...")
    load_fact(engine, fact_sales, config.TABLE_FACT_SALES)

    print("[LOAD] Carga del Data Mart completada.")
    return engine
