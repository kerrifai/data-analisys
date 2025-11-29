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
    """Convierte una serie en lista reemplazando NaN/Inf por None
    para que JSON no falle."""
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
    """Ventas mensuales y crecimiento porcentual.

    Devuelve:
    {
      "labels": ["2024-01", ...],
      "sales": [...],
      "growth_pct": [...],
      "cumulative": [...]
    }
    """
    csv_path = EXPORT_DIR / "monthly_growth.csv"
    if not csv_path.exists():
        return {"labels": [], "sales": [], "growth_pct": [], "cumulative": []}

    df = pd.read_csv(csv_path)

    labels = [f"{int(y)}-{int(m):02d}" for y, m in zip(df["year"], df["month"])]
    cumulative = df["monthly_sales"].cumsum()

    return {
        "labels": labels,
        "sales": _safe_list(df["monthly_sales"]),
        "growth_pct": _safe_list(df["growth_pct"]),
        "cumulative": _safe_list(cumulative),
    }


@app.get("/api/category-sales")
def api_category_sales():
    """Ventas por categoría de producto.

    Devuelve:
    {
      "labels": [...],
      "sales": [...],
      "units": [...]
    }
    """
    csv_path = EXPORT_DIR / "product_category_sales.csv"
    if not csv_path.exists():
        return {"labels": [], "sales": [], "units": []}

    df = pd.read_csv(csv_path)

    return {
        "labels": df["category"].tolist(),
        "sales": _safe_list(df["total_sales"]),
        "units": _safe_list(df["units"]),
    }


@app.get("/api/segment-sales")
def api_segment_sales():
    """Ventas por segmento de cliente.

    Devuelve:
    {
      "labels": [...],
      "revenue": [...],
      "customers": [...],
      "share_pct": [...]
    }
    """
    csv_path = EXPORT_DIR / "segment_sales.csv"
    if not csv_path.exists():
        return {"labels": [], "revenue": [], "customers": [], "share_pct": []}

    df = pd.read_csv(csv_path)
    total_revenue = df["revenue"].sum() or 1.0
    share_pct = df["revenue"] / total_revenue * 100.0

    return {
        "labels": df["segment"].tolist(),
        "revenue": _safe_list(df["revenue"]),
        "customers": _safe_list(df["customers"]),
        "share_pct": _safe_list(share_pct),
    }


@app.get("/api/top-customers")
def api_top_customers():
    """Top clientes por ventas y margen.

    Devuelve:
    {
      "labels": [...],
      "sales": [...],
      "margin": [...],
      "margin_pct": [...]
    }
    """
    csv_path = EXPORT_DIR / "top_customers.csv"
    if not csv_path.exists():
        return {"labels": [], "sales": [], "margin": [], "margin_pct": []}

    df = pd.read_csv(csv_path)

    margin_pct = (df["total_margin"] / df["total_sales"]) * 100.0

    return {
        "labels": df["customer_name"].tolist(),
        "sales": _safe_list(df["total_sales"]),
        "margin": _safe_list(df["total_margin"]),
        "margin_pct": _safe_list(margin_pct),
    }


@app.get("/health")
def health():
    return {"status": "ok"}
