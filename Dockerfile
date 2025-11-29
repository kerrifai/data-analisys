# Dockerfile

FROM python:3.12-slim

WORKDIR /app

# Dependencias del sistema (psycopg2, compilación básica, etc.)
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Requisitos Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos TODO el código
COPY . .

# Comando por defecto: ETL
CMD ["uvicorn", "web.main:app", "--host", "0.0.0.0", "--port", "8000"]
