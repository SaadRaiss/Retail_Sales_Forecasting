import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
import matplotlib.pyplot as plt

# ============================================================
# 1️⃣ Chargement
# ============================================================

df = pd.read_csv("data/regression/monthly_ca_regression.csv")

expected_cols = {"month_date", "ca_brut", "t", "month"}
missing = expected_cols - set(df.columns)
assert not missing, f"Colonnes manquantes : {missing}"

df = df.sort_values("month_date").reset_index(drop=True)

# ============================================================
# 2️⃣ Feature engineering — saisonnalité cyclique
# ============================================================

df["month_sin"] = np.sin(2 * np.pi * df["month"] / 12)
df["month_cos"] = np.cos(2 * np.pi * df["month"] / 12)

# ============================================================
# 3️⃣ Split temporel (identique à la baseline)
# ============================================================

split_ratio = 0.8
split_index = int(len(df) * split_ratio)

train = df.iloc[:split_index]
test = df.iloc[split_index:]

X_train = train[["t", "month_sin", "month_cos"]]
y_train = train["ca_brut"]

X_test = test[["t", "month_sin", "month_cos"]]
y_test = test["ca_brut"]

# ============================================================
# 4️⃣ Entraînement
# ============================================================

model = LinearRegression()
model.fit(X_train, y_train)

# ============================================================
# 5️⃣ Prédictions
# ============================================================

y_pred_test = model.predict(X_test)

# ============================================================
# 6️⃣ Évaluation
# ============================================================

mae = mean_absolute_error(y_test, y_pred_test)
rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
mape = np.mean(np.abs((y_test - y_pred_test) / y_test)) * 100

print("=== Performance modèle (régression + sin/cos) ===")
print(f"MAE  : {mae:,.0f}")
print(f"RMSE : {rmse:,.0f}")
print(f"MAPE : {mape:.2f}%")

print("\nCoefficients :")
print(f"t         : {model.coef_[0]:,.2f}")
print(f"month_sin : {model.coef_[1]:,.2f}")
print(f"month_cos : {model.coef_[2]:,.2f}")
print(f"Intercept : {model.intercept_:,.2f}")

# ============================================================
# 7️⃣ Visualisation
# ============================================================

plt.figure(figsize=(10, 5))
plt.plot(df["month_date"], df["ca_brut"], label="CA réel", marker="o")
plt.plot(test["month_date"], y_pred_test, label="CA prédit (test)", linestyle="--")
plt.axvline(test["month_date"].iloc[0], color="red", linestyle=":", label="Début test")
plt.legend()
plt.title("Régression linéaire avec saisonnalité cyclique (sin/cos)")
plt.xlabel("Date")
plt.ylabel("CA brut")
plt.tight_layout()
plt.show()
