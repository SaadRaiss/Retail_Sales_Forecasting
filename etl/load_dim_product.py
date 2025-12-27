import pandas as pd
from sqlalchemy import create_engine
import psycopg2

# ============================================================
# 1️⃣ Chargement des données STAGING (UTF-8 SAFE)
# ============================================================

df = pd.read_csv("data/staging/online_retail_prepared.csv")

# ============================================================
# 2️⃣ Construction de DimProduct
# ============================================================

# Sélection des colonnes utiles
dim_product = df[["product_id", "Description"]].copy()

# Gestion des descriptions manquantes
dim_product["Description"] = dim_product["Description"].fillna("UNKNOWN PRODUCT")

# Déduplication (1 ligne par produit)
dim_product = dim_product.drop_duplicates(subset=["product_id"])

# Renommage pour correspondre au schéma SQL
dim_product = dim_product.rename(columns={
    "Description": "product_name"
})

print("Aperçu DimProduct :")
print(dim_product.head())
print("Nombre de produits uniques :", len(dim_product))

# ============================================================
# 3️⃣ Connexion PostgreSQL (ASCII SAFE)
# ============================================================

conn = psycopg2.connect(
    dbname="retail_dw",
    user="postgres",
    password="postgres123",  # ASCII ONLY
    host="localhost",
    port="5432"
)

engine = create_engine(
    "postgresql+psycopg2://",
    creator=lambda: conn
)

# ============================================================
# 4️⃣ Nettoyage table cible (phase build DW)
# ============================================================

with conn.cursor() as cur:
    cur.execute("TRUNCATE TABLE retail_dw.dim_product CASCADE;")
    conn.commit()

# ============================================================
# 5️⃣ Insertion dans DimProduct
# ============================================================

dim_product.to_sql(
    name="dim_product",
    con=engine,
    schema="retail_dw",
    if_exists="append",
    index=False
)

print("✅ DimProduct chargée avec succès.")
