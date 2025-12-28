import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
import matplotlib.pyplot as plt

# ============================================================
# 1️⃣ Chargement du dataset
# ============================================================

df = pd.read_csv("data/regression/monthly_ca_regression.csv")

# Vérification des colonnes attendues
expected_cols = {"month_date", "ca_brut", "t", "month"}
missing = expected_cols - set(df.columns)
assert not missing, f"Colonnes manquantes : {missing}"

# ============================================================
# 2️⃣ Tri temporel (sécurité)
# ============================================================

df = df.sort_values("month_date").reset_index(drop=True)

# ============================================================
# 3️⃣ Split train / test temporel
# ============================================================

split_ratio = 0.8
split_index = int(len(df) * split_ratio)

train = df.iloc[:split_index]
test = df.iloc[split_index:]

X_train = train[["t"]]
y_train = train["ca_brut"]

X_test = test[["t"]]
y_test = test["ca_brut"]

# ============================================================
# 4️⃣ Entraînement régression linéaire
# ============================================================

model = LinearRegression()
model.fit(X_train, y_train)

# ============================================================
# 5️⃣ Prédictions
# ============================================================

y_pred_train = model.predict(X_train)
y_pred_test = model.predict(X_test)

# ============================================================
# 6️⃣ Évaluation
# ============================================================

mae = mean_absolute_error(y_test, y_pred_test)
rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))

print("=== Performance modèle (baseline) ===")
print(f"MAE  : {mae:,.0f}")
print(f"RMSE : {rmse:,.0f}")

print("\nCoefficient de tendance :", model.coef_[0])
print("Intercept :", model.intercept_)

# ============================================================
# 7️⃣ Visualisation réel vs prédit
# ============================================================

plt.figure(figsize=(10, 5))
plt.plot(df["month_date"], df["ca_brut"], label="CA réel", marker="o")
plt.plot(test["month_date"], y_pred_test, label="CA prédit (test)", linestyle="--")
plt.axvline(test["month_date"].iloc[0], color="red", linestyle=":", label="Début test")
plt.legend()
plt.title("Régression linéaire — CA mensuel")
plt.xlabel("Date")
plt.ylabel("CA brut")
plt.tight_layout()
plt.show()
