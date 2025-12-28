import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
import matplotlib.pyplot as plt

# ============================================================
# 1️⃣ Chargement du dataset
# ============================================================

df = pd.read_csv("data/regression/monthly_ca_regression.csv")

expected_cols = {"month_date", "ca_brut", "t", "month"}
missing = expected_cols - set(df.columns)
assert not missing, f"Colonnes manquantes : {missing}"

df = df.sort_values("month_date").reset_index(drop=True)

# ============================================================
# 2️⃣ Feature engineering — saisonnalité (one-hot mois)
# ============================================================

df_fe = pd.get_dummies(df, columns=["month"], drop_first=True)

# ============================================================
# 3️⃣ Split temporel (identique à la baseline)
# ============================================================

split_ratio = 0.8
split_index = int(len(df_fe) * split_ratio)

train = df_fe.iloc[:split_index]
test = df_fe.iloc[split_index:]

X_train = train.drop(columns=["month_date", "ca_brut"])
y_train = train["ca_brut"]

X_test = test.drop(columns=["month_date", "ca_brut"])
y_test = test["ca_brut"]

# ============================================================
# 4️⃣ Entraînement du modèle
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

print("=== Performance modèle (régression + saisonnalité) ===")
print(f"MAE  : {mae:,.0f}")
print(f"RMSE : {rmse:,.0f}")

# ============================================================
# 7️⃣ Interprétation rapide des coefficients
# ============================================================

coef_df = pd.DataFrame({
    "feature": X_train.columns,
    "coefficient": model.coef_
}).sort_values(by="coefficient", ascending=False)

print("\nTop effets positifs :")
print(coef_df.head(5))

print("\nTop effets négatifs :")
print(coef_df.tail(5))

# ============================================================
# 8️⃣ Visualisation réel vs prédit
# ============================================================

plt.figure(figsize=(10, 5))
plt.plot(df["month_date"], df["ca_brut"], label="CA réel", marker="o")
plt.plot(test["month_date"], y_pred_test, label="CA prédit (test)", linestyle="--")
plt.axvline(test["month_date"].iloc[0], color="red", linestyle=":", label="Début test")
plt.legend()
plt.title("Régression linéaire avec saisonnalité — CA mensuel")
plt.xlabel("Date")
plt.ylabel("CA brut")
plt.tight_layout()
plt.show()
