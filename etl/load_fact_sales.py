import pandas as pd
from sqlalchemy import create_engine
import psycopg2

# ============================================================
# 1️⃣ Chargement des données STAGING
# ============================================================

df = pd.read_csv(
    "data/staging/online_retail_prepared.csv",
    parse_dates=["InvoiceDate"]
)

# Normalisation pays (DOIT matcher DimCountry)
df["Country"] = df["Country"].str.strip().str.upper()

# ============================================================
# 2️⃣ Connexion PostgreSQL
# ============================================================

conn = psycopg2.connect(
    dbname="retail_dw",
    user="postgres",
    password="postgres123",   # ASCII ONLY
    host="localhost",
    port="5432"
)

engine = create_engine(
    "postgresql+psycopg2://",
    creator=lambda: conn
)

# ============================================================
# 3️⃣ Chargement des dimensions nécessaires
# ============================================================

dim_country = pd.read_sql(
    "SELECT country_id, country_name FROM retail_dw.dim_country",
    conn
)

# ============================================================
# 4️⃣ Mapping des clés étrangères
# ============================================================

# Join sur le pays
df_fact = df.merge(
    dim_country,
    left_on="Country",
    right_on="country_name",
    how="left"
)

# Vérification FK pays
if df_fact["country_id"].isna().any():
    raise ValueError("❌ Certains pays n'ont pas été mappés vers DimCountry.")

# Sélection des colonnes FACT
fact_sales = df_fact[[
    "date_id",
    "product_id",
    "country_id",
    "Quantity",
    "UnitPrice",
    "total_amount"
]].rename(columns={
    "Quantity": "quantity",
    "UnitPrice": "unit_price"
})

print("Aperçu FactSales :")
print(fact_sales.head())
print("Nombre de lignes FactSales :", len(fact_sales))

# ============================================================
# 5️⃣ Nettoyage table cible (phase build)
# ============================================================

with conn.cursor() as cur:
    cur.execute("TRUNCATE TABLE retail_dw.fact_sales;")
    conn.commit()

# ============================================================
# 6️⃣ Insertion dans FactSales (PERFORMANCE SAFE)
# ============================================================

fact_sales.to_sql(
    name="fact_sales",
    con=engine,
    schema="retail_dw",
    if_exists="append",
    index=False,
    chunksize=10_000,
    method="multi"
)

print("✅ FactSales chargée avec succès.")
