import pandas as pd
from sqlalchemy import create_engine
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================
# 1️⃣ Connexion PostgreSQL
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
# 2️⃣ Requête SQL — CA brut mensuel (produits référencés)
# ============================================================

query = """
SELECT
    d.year,
    d.month,
    DATE_TRUNC('month', d.full_date)::date AS month_date,
    SUM(f.total_amount) AS ca_brut
FROM retail_dw.fact_sales f
JOIN retail_dw.dim_date d
    ON f.date_id = d.date_id
WHERE
    f.quantity > 0
    AND f.product_id IS NOT NULL
GROUP BY
    d.year, d.month, month_date
ORDER BY
    month_date;
"""

df = pd.read_sql(query, engine)

# ============================================================
# 3️⃣ Contrôles qualité
# ============================================================

print("Aperçu dataset mensuel :")
print(df.head())

print("\nNombre de mois :", len(df))
print("\nValeurs manquantes :")
print(df.isna().sum())

# ============================================================
# 4️⃣ Feature temporelle simple
# ============================================================

df = df.sort_values("month_date").reset_index(drop=True)
df["t"] = range(1, len(df) + 1)

# ============================================================
# 5️⃣ Sauvegarde pour le ML
# ============================================================

df.to_csv("data/regression/monthly_ca_regression.csv", index=False)
print("✅ Dataset mensuel prêt pour la régression.")
