import pandas as pd
from sqlalchemy import create_engine
import psycopg2
import re
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================================
# 1️⃣ Chargement des données STAGING
# ============================================================

df = pd.read_csv("data/staging/online_retail_prepared.csv")

# ============================================================
# 2️⃣ Filtrage STRICT des vrais produits
#    Règle : product_id = chiffres uniquement
# ============================================================

# On garde uniquement les StockCode numériques
df = df[df["product_id"].str.match(r"^\d+$", na=False)]

# ============================================================
# 3️⃣ Préparation DimProduct
# ============================================================

products = df[["product_id", "Description"]].copy()

products["Description"] = (
    products["Description"]
    .fillna("UNKNOWN PRODUCT")
    .str.strip()
    .str.upper()
)

# ============================================================
# 4️⃣ Déduplication (1 ligne par product_id)
# ============================================================

dim_product = (
    products
    .groupby("product_id")["Description"]
    .agg(lambda x: x.value_counts().idxmax())
    .reset_index()
)

dim_product = dim_product.rename(columns={
    "Description": "product_name"
})

# ============================================================
# 5️⃣ Contrôle qualité
# ============================================================

print("Produits finaux :", len(dim_product))
print("Product_id uniques :", dim_product["product_id"].nunique())

assert dim_product["product_id"].str.match(r"^\d+$").all(), \
    "❌ DimProduct contient encore des codes non numériques"

# ============================================================
# 6️⃣ Connexion PostgreSQL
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
# 7️⃣ Rechargement DimProduct
# ============================================================

with conn.cursor() as cur:
    cur.execute("TRUNCATE TABLE retail_dw.dim_product CASCADE;")
    conn.commit()

dim_product.to_sql(
    name="dim_product",
    con=engine,
    schema="retail_dw",
    if_exists="append",
    index=False
)

print("✅ DimProduct nettoyée et rechargée.")
