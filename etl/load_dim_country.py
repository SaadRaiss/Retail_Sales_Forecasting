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

df = pd.read_csv("data/staging/online_retail_prepared.csv")

# ============================================================
# 2️⃣ Construction de DimCountry
# ============================================================

dim_country = df[["Country"]].copy()

# Nettoyage des libellés
dim_country["Country"] = (
    dim_country["Country"]
    .str.strip()
    .str.upper()
)

# Suppression des doublons
dim_country = dim_country.drop_duplicates()

# Renommage pour correspondre au schéma SQL
dim_country = dim_country.rename(columns={
    "Country": "country_name"
})

print("Aperçu DimCountry :")
print(dim_country.head())
print("Nombre de pays distincts :", len(dim_country))

# ============================================================
# 3️⃣ Connexion PostgreSQL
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
# 4️⃣ Nettoyage table cible (phase build DW)
# ============================================================

with conn.cursor() as cur:
    cur.execute("TRUNCATE TABLE retail_dw.dim_country CASCADE;")
    conn.commit()

# ============================================================
# 5️⃣ Insertion dans DimCountry
# ============================================================

dim_country.to_sql(
    name="dim_country",
    con=engine,
    schema="retail_dw",
    if_exists="append",
    index=False
)

print("✅ DimCountry chargée avec succès.")
