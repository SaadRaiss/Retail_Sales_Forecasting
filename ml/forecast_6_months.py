import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

# ============================================================
# 1️⃣ Chargement des données
# ============================================================

df = pd.read_csv("data/regression/monthly_ca_regression.csv")
df = df.sort_values("month_date").reset_index(drop=True)

# Features cycliques
df["month_sin"] = np.sin(2 * np.pi * df["month"] / 12)
df["month_cos"] = np.cos(2 * np.pi * df["month"] / 12)

X = df[["t", "month_sin", "month_cos"]]
y = df["ca_brut"]

# ============================================================
# 2️⃣ Entraînement sur tout l'historique
# ============================================================

model = LinearRegression()
model.fit(X, y)

# ============================================================
# 3️⃣ Construction des 6 mois futurs
# ============================================================

last_t = df["t"].iloc[-1]
last_date = pd.to_datetime(df["month_date"].iloc[-1])

future = []

for i in range(1, 7):
    future_date = last_date + pd.DateOffset(months=i)
    month = future_date.month
    t = last_t + i

    future.append({
        "month_date": future_date,
        "t": t,
        "month": month,
        "month_sin": np.sin(2 * np.pi * month / 12),
        "month_cos": np.cos(2 * np.pi * month / 12)
    })

future_df = pd.DataFrame(future)

# ============================================================
# 4️⃣ Prédiction
# ============================================================

future_df["ca_forecast"] = model.predict(
    future_df[["t", "month_sin", "month_cos"]]
)

# ============================================================
# 5️⃣ Export pour Power BI
# ============================================================

future_df.to_csv(
    "data/regression/ca_forecast_6_months.csv",
    index=False
)

print("✅ Prévisions 6 mois générées avec succès.")
print(future_df[["month_date", "ca_forecast"]])
