import pandas as pd
from sqlalchemy import create_engine
import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================================
# 1️⃣ Chargement des données STAGING
# ============================================================

df = pd.read_csv(
    "data/staging/online_retail_prepared.csv",
    parse_dates=["InvoiceDate"]
)

# ============================================================
# 2️⃣ Construction CORRECTE de DimDate (GRAIN = JOUR)
# ============================================================

# On tronque l'heure → date pure
df["date"] = df["InvoiceDate"].dt.date

# Génération date_id à partir de la date (YYYYMMDD)
df["date_id"] = pd.to_datetime(df["date"]).dt.strftime("%Y%m%d").astype(int)

# Une seule ligne par jour
dim_date = (
    df[["date", "date_id"]]
    .drop_duplicates()
    .sort_values("date")
)

# ============================================================
# 3️⃣ Enrichissement calendaire
# ============================================================

dim_date["day"] = pd.to_datetime(dim_date["date"]).dt.day
dim_date["month"] = pd.to_datetime(dim_date["date"]).dt.month
dim_date["month_name"] = pd.to_datetime(dim_date["date"]).dt.month_name()
dim_date["year"] = pd.to_datetime(dim_date["date"]).dt.year
dim_date["quarter"] = pd.to_datetime(dim_date["date"]).dt.quarter

# Renommage pour correspondre EXACTEMENT au schéma SQL
dim_date = dim_date.rename(columns={
    "date": "full_date"
})

print("Aperçu DimDate :")
print(dim_date.head())
print("Nombre de dates (jours uniques) :", len(dim_date))

# ============================================================
# 4️⃣ Connexion PostgreSQL (ASCII SAFE)
# ============================================================

conn = psycopg2.connect(
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT")
)

engine = create_engine(
    "postgresql+psycopg2://",
    creator=lambda: conn
)

# ============================================================
# 5️⃣ Sécurisation : on vide DimDate AVANT insertion
# ============================================================

with conn.cursor() as cur:
    cur.execute("TRUNCATE TABLE retail_dw.dim_date CASCADE;")
    conn.commit()

# ============================================================
# 6️⃣ Insertion DimDate
# ============================================================

dim_date.to_sql(
    name="dim_date",
    con=engine,
    schema="retail_dw",
    if_exists="append",
    index=False
)

print("✅ DimDate chargée correctement (1 ligne par jour).")
