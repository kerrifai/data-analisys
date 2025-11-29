"""
Pipeline ETL principal para el Cortizo DataHub.

Uso típico desde terminal:

    python -m etl.pipeline

Asume:
- PostgreSQL levantado
- Base de datos y usuario creados
- Esquema creado ejecutando sql/create_schema.sql
"""

from . import extract, transform, load, reports


from etl import extract, transform, load, reports


def run_full_refresh():
    print("[ETL] Iniciando extracción...")
    df_customers, df_products, df_sales = extract.extract_all()

    print("[ETL] Iniciando transformación...")
    dim_customer, dim_product, dim_date, fact_sales = transform.transform_all(
        df_customers, df_products, df_sales
    )

    print("[ETL] Cargando en PostgreSQL...")
    # load_all debe devolver el engine SQLAlchemy
    engine = load.load_all(dim_customer, dim_product, dim_date, fact_sales)

    print("[ETL] Generando informes...")
    reports.generate_reports(engine)

    print("[ETL] Proceso completado correctamente.")


if __name__ == "__main__":
    run_full_refresh()
