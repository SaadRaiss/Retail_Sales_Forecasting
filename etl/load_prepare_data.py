import pandas as pd
import os

# ============================================================
# 0️⃣ Fonction de normalisation UTF-8 (ANTI PROBLÈME POSTGRES)
# ============================================================

def normalize_utf8(text):
    """
    Garantit que les champs texte sont compatibles UTF-8
    pour insertion PostgreSQL (UTF8).
    """
    if isinstance(text, str):
        return text.encode("utf-8", errors="ignore").decode("utf-8").strip()
    return text


# ============================================================
# 1️⃣ Chargement du CSV BRUT
# ============================================================

df = pd.read_csv(
    "data/raw/online_retail.csv",
    encoding="ISO-8859-1"
)

print(df.head())
print(df.info())


# ============================================================
# 2️⃣ Nettoyage MINIMAL justifié métier
# ============================================================

# Champs indispensables
df = df.dropna(subset=["InvoiceDate", "StockCode"])

# Ventes invalides
df = df[df["UnitPrice"] > 0]
df = df[df["Quantity"] != 0]

# Typage
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["Quantity"] = df["Quantity"].astype(int)
df["UnitPrice"] = df["UnitPrice"].astype(float)


# ============================================================
# 3️⃣ NORMALISATION ENCODAGE (CRUCIAL)
# ============================================================

df["Description"] = df["Description"].apply(normalize_utf8)
df["Country"] = df["Country"].apply(normalize_utf8)


# ============================================================
# 4️⃣ Création des champs Data Warehouse
# ============================================================

df["date_id"] = df["InvoiceDate"].dt.strftime("%Y%m%d").astype(int)
df["product_id"] = df["StockCode"].astype(str)
df["total_amount"] = df["Quantity"] * df["UnitPrice"]


# ============================================================
# 5️⃣ Contrôles qualité
# ============================================================

print("Nombre total de lignes :", len(df))
print("\nValeurs manquantes par colonne :")
print(df.isna().sum())

print("\nStatistiques Quantity :")
print(df["Quantity"].describe())

print("\nStatistiques UnitPrice :")
print(df["UnitPrice"].describe())

print("\nPlage de dates :")
print(df["InvoiceDate"].min(), "→", df["InvoiceDate"].max())

print("\nTop pays :")
print(df["Country"].value_counts().head(10))


# ============================================================
# 6️⃣ Export STAGING (source de vérité intermédiaire)
# ============================================================

os.makedirs("data/staging", exist_ok=True)

df.to_csv(
    "data/staging/online_retail_prepared.csv",
    index=False,
    encoding="utf-8"
)

print("✅ Données préparées exportées en UTF-8 (staging).")
