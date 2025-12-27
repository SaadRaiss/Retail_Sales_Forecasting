import pandas as pd
from sqlalchemy import create_engine
import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================================
# 1️⃣ Chargement des données préparées
# ============================================================

df = pd.read_csv("data/staging/online_retail_prepared.csv")

# ============================================================
# 2️⃣ Connexion PostgreSQL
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
# 3️⃣ Chargement DimCountry depuis PostgreSQL
# ============================================================

dim_country = pd.read_sql(
    "SELECT country_id, country_name FROM retail_dw.dim_country",
    engine
)

# ============================================================
# 4️⃣ Normalisation AVANT mapping
# ============================================================

df["Country_norm"] = (
    df["Country"]
    .astype(str)
    .str.strip()
    .str.upper()
)

dim_country["country_name_norm"] = (
    dim_country["country_name"]
    .astype(str)
    .str.strip()
    .str.upper()
)

# ============================================================
# 5️⃣ Mapping Country → country_id
# ============================================================

df = df.merge(
    dim_country[["country_id", "country_name_norm"]],
    left_on="Country_norm",
    right_on="country_name_norm",
    how="left"
)

# ============================================================
# 6️⃣ Contrôle qualité EXPLICITE
# ============================================================

missing = df[df["country_id"].isna()]["Country"].value_counts()

if not missing.empty:
    print("❌ Pays non mappés :")
    print(missing)
    raise ValueError("Mapping country échoué — voir pays non mappés ci-dessus")

print("✅ Mapping country réussi")


# ============================================================
# 5️⃣ Identification des vrais produits
# ============================================================

df["is_real_product"] = df["product_id"].str.match(r"^\d+$", na=False)

# ============================================================
# 6️⃣ Construction fact_sales
# ============================================================

fact_sales = pd.DataFrame({
    "sales_id": range(1, len(df) + 1),
    "date_id": df["date_id"],
    "country_id": df["country_id"],
    "product_id": df["product_id"].where(df["is_real_product"]),
    "quantity": df["Quantity"],
    "unit_price": df["UnitPrice"],
    "total_amount": df["total_amount"]
})

# ============================================================
# 7️⃣ Contrôles qualité
# ============================================================

print("Lignes fact_sales :", len(fact_sales))
print("Produits réels :", fact_sales["product_id"].notna().sum())
print("Lignes non-produit :", fact_sales["product_id"].isna().sum())

# ============================================================
# 8️⃣ Rechargement table fact_sales
# ============================================================

with conn.cursor() as cur:
    cur.execute("TRUNCATE TABLE retail_dw.fact_sales CASCADE;")
    conn.commit()

fact_sales.to_sql(
    name="fact_sales",
    con=engine,
    schema="retail_dw",
    if_exists="append",
    index=False
)

print("✅ FactSales chargée correctement.")
