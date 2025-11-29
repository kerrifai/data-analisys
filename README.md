# Project Data Pipeline

This repository provides a simple ETL pipeline structure, sample raw datasets, SQL DDL scripts and documentation.

Layout

```
├── data_raw/                Raw CSV files that contain source data (customers, products, sales)
├── data_clean/              Output folder for cleaned CSV files
├── etl/                     Python ETL modules (extract, transform, load, pipeline)
├── sql/                     SQL scripts for table creation, datamart, and analytics
├── bi/                      Power BI dashboard placeholder (replace with .pbix)
├── docs/                    Architecture diagrams, data dictionary, processes and improvements
└── README.md
```

Quick start

- Install dependencies (Python >= 3.8 recommended) and pandas

```powershell
python -m pip install pandas
```

- Run the pipeline

```powershell
cd etl
python pipeline.py
```

Files to update

- Add real `arquitectura.png` into `docs/`.
- Replace the Power BI placeholder with a real `.pbix` file.
- Add tests and CI for the ETL pipeline.

License

- Add a license file if desired.
