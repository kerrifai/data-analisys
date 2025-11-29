from pathlib import Path
import math

import pandas as pd
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent.parent  # /app
WEB_STATIC_DIR = BASE_DIR / "web" / "static"
EXPORT_DIR = BASE_DIR / "export" / "powerbi"

app = FastAPI(title="Cortizo DataHub")

app.mount(
    "/static",
    StaticFiles(directory=str(WEB_STATIC_DIR)),
    name="static",
)


@app.get("/")
def root():
    index_path = WEB_STATIC_DIR / "index.html"
    return FileResponse(str(index_path))


# =========================
#  HELPERS
# =========================
def _safe_list(series):
    """
    Convierte una serie en lista reemplazando NaN/Inf por None
    para que JSON no falle.
    """
    out = []
    for v in series:
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            out.append(None)
        else:
            out.append(v)
    return out


# =========================
#  ENDPOINTS PARA LAS GRÁFICAS
# =========================

@app.get("/api/monthly-growth")
def api_monthly_growth():
    """
    Devuelve:
    {
      "labels": ["2024-01", "2024-02", ...],
      "sales": [32863.84, ...],
      "growth_pct": [15.05, -24.83, ...]
    }
    """
    csv_path = EXPORT_DIR / "monthly_growth.csv"
    if not csv_path.exists():
        return {"labels": [], "sales": [], "growth_pct": []}

    df = pd.read_csv(csv_path)

    # Etiqueta tipo YYYY-MM
    labels = [f"{int(y)}-{int(m):02d}" for y, m in zip(df["year"], df["month"])]

    return {
        "labels": labels,
        "sales": _safe_list(df["monthly_sales"]),
        "growth_pct": _safe_list(df["growth_pct"]),
    }


@app.get("/api/category-sales")
def api_category_sales():
    """
    Ventas por categoría de producto.
    FRONT espera:
    {
      "labels": [...],
      "sales": [...]
    }
    """
    csv_path = EXPORT_DIR / "product_category_sales.csv"
    if not csv_path.exists():
        return {"labels": [], "sales": []}

    df = pd.read_csv(csv_path)

    return {
        "labels": df["category"].tolist(),
        "sales": _safe_list(df["total_sales"]),
    }


@app.get("/api/segment-sales")
def api_segment_sales():
    """
    Ventas por segmento de cliente.
    FRONT espera:
    {
      "labels": [...],
      "revenue": [...],
      "customers": [...]
    }
    """
    csv_path = EXPORT_DIR / "segment_sales.csv"
    if not csv_path.exists():
        return {"labels": [], "revenue": [], "customers": []}

    df = pd.read_csv(csv_path)

    return {
        "labels": df["segment"].tolist(),
        "revenue": _safe_list(df["revenue"]),
        "customers": _safe_list(df["customers"]),
    }


@app.get("/api/top-customers")
def api_top_customers():
    """
    Top clientes por ventas.
    FRONT espera:
    {
      "labels": [...],
      "sales": [...]
    }
    """
    csv_path = EXPORT_DIR / "top_customers.csv"
    if not csv_path.exists():
        return {"labels": [], "sales": []}

    df = pd.read_csv(csv_path)

    return {
        "labels": df["customer_name"].tolist(),
        "sales": _safe_list(df["total_sales"]),
    }


@app.get("/health")
def health():
    return {"status": "ok"}
