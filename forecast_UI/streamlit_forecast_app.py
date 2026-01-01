import streamlit as st
import pandas as pd
import numpy as np
import os
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Prévisions des ventes - Canada", layout="wide")
st.markdown("""
    <style>
    body, .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
    }
    .kpi-card {
        background: linear-gradient(90deg, #4F8BF9 0%, #34C6D8 100%);
        color: white;
        border-radius: 12px;
        padding: 24px 16px;
        margin-bottom: 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
        text-align: center;
    }
    .kpi-title {font-size: 1.1rem; font-weight: 500; margin-bottom: 4px;}
    .kpi-value {font-size: 2rem; font-weight: 700;}
    .metric-card {
        background: white;
        border-radius: 8px;
        padding: 16px;
        margin: 8px 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .metric-label {font-size: 0.9rem; color: #666; font-weight: 500;}
    .metric-value {font-size: 1.4rem; color: #2C3E50; font-weight: 600;}
    </style>
""", unsafe_allow_html=True)

st.title("Prévisions du chiffre d'affaires (6 mois)")

# Chargement des données de prévision et historiques
forecast_path = os.path.join(".", "data", "forecast", "ca_forecast_6_months.csv")
historical_path = os.path.join(".", "data", "regression", "monthly_ca_regression.csv")

try:
    forecast_df = pd.read_csv(forecast_path)
    historical_df = pd.read_csv(historical_path)
    
    # Conversion des dates
    forecast_df['month_date'] = pd.to_datetime(forecast_df['month_date'])
    historical_df['month_date'] = pd.to_datetime(historical_df['month_date'])
    
    st.success("Données chargées avec succès.")
except Exception as e:
    st.error(f"Erreur lors du chargement des données: {e}")
    st.stop()

# Calcul des features cycliques pour les données historiques
historical_df["month_sin"] = np.sin(2 * np.pi * historical_df["month"] / 12)
historical_df["month_cos"] = np.cos(2 * np.pi * historical_df["month"] / 12)

# Calcul des métriques de performance du modèle
X_hist = historical_df[["t", "month_sin", "month_cos"]]
y_hist = historical_df["ca_brut"]
model = LinearRegression()
model.fit(X_hist, y_hist)
y_pred_hist = model.predict(X_hist)

rmse = np.sqrt(mean_squared_error(y_hist, y_pred_hist))
mae = mean_absolute_error(y_hist, y_pred_hist)
r2 = r2_score(y_hist, y_pred_hist)
mape = np.mean(np.abs((y_hist - y_pred_hist) / y_hist)) * 100

# KPIs en haut (prévisions)
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f'<div class="kpi-card"><div class="kpi-title">CA moyen</div><div class="kpi-value">{forecast_df["ca_forecast"].mean():,.0f} €</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown(f'<div class="kpi-card"><div class="kpi-title">CA min</div><div class="kpi-value">{forecast_df["ca_forecast"].min():,.0f} €</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="kpi-card"><div class="kpi-title">CA max</div><div class="kpi-value">{forecast_df["ca_forecast"].max():,.0f} €</div></div>', unsafe_allow_html=True)
with col4:
    st.markdown(f'<div class="kpi-card"><div class="kpi-title">Écart-type</div><div class="kpi-value">{forecast_df["ca_forecast"].std():,.0f} €</div></div>', unsafe_allow_html=True)

# Métriques de performance du modèle
st.subheader("📊 Métriques de performance du modèle")
metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
with metric_col1:
    st.markdown(f'<div class="metric-card"><div class="metric-label">R² Score</div><div class="metric-value">{r2:.4f}</div></div>', unsafe_allow_html=True)
with metric_col2:
    st.markdown(f'<div class="metric-card"><div class="metric-label">RMSE (€)</div><div class="metric-value">{rmse:,.0f}</div></div>', unsafe_allow_html=True)
with metric_col3:
    st.markdown(f'<div class="metric-card"><div class="metric-label">MAE (€)</div><div class="metric-value">{mae:,.0f}</div></div>', unsafe_allow_html=True)
with metric_col4:
    st.markdown(f'<div class="metric-card"><div class="metric-label">MAPE (%)</div><div class="metric-value">{mape:.2f}%</div></div>', unsafe_allow_html=True)

# Dashboard interactif avec filtres
st.subheader("🎛️ Options d'affichage")
col_viz1, col_viz2 = st.columns([2, 2])
with col_viz1:
    date_range = st.slider(
        "Sélectionner la plage de mois à afficher",
        min_value=0,
        max_value=len(historical_df) - 1,
        value=(max(0, len(historical_df) - 24), len(historical_df) - 1),
        step=1
    )
with col_viz2:
    chart_type = st.radio(
        "Type de visualisation",
        options=["Courbe avec aire", "Barres", "Les deux"],
        horizontal=True
    )

# Préparation des données pour le graphique combiné
hist_display = historical_df.iloc[date_range[0]:date_range[1]+1].copy()
combined_df = pd.concat([hist_display, forecast_df], ignore_index=True)
combined_df['source'] = ['Historique'] * len(hist_display) + ['Prévision'] * len(forecast_df)
combined_df['ca_value'] = combined_df['ca_brut'].fillna(combined_df['ca_forecast'])

# Créer les deux graphiques
fig_combined = go.Figure()

# Données historiques
fig_combined.add_trace(go.Scatter(
    x=hist_display['month_date'],
    y=hist_display['ca_brut'],
    mode='lines+markers',
    name='Historique',
    line=dict(color='#4F8BF9', width=3),
    marker=dict(size=6),
    fill='tozeroy',
    fillcolor='rgba(79, 139, 249, 0.2)'
))

# Prévisions
fig_combined.add_trace(go.Scatter(
    x=forecast_df['month_date'],
    y=forecast_df['ca_forecast'],
    mode='lines+markers',
    name='Prévision',
    line=dict(color='#34C6D8', width=3, dash='dash'),
    marker=dict(size=8, symbol='diamond'),
    fill='tozeroy',
    fillcolor='rgba(52, 198, 216, 0.15)'
))

fig_combined.update_layout(
    title="📈 Historique + Prévisions (6 mois)",
    xaxis_title="Mois",
    yaxis_title="CA (€)",
    template="plotly_white",
    title_x=0.5,
    hovermode='x unified',
    height=450
)
fig_combined.update_yaxes(tickformat=",.0f")

fig_bar = go.Figure()

# Barres historiques
fig_bar.add_trace(go.Bar(
    x=hist_display['month_date'],
    y=hist_display['ca_brut'],
    name='Historique',
    marker=dict(color='#4F8BF9')
))

# Barres prévisions
fig_bar.add_trace(go.Bar(
    x=forecast_df['month_date'],
    y=forecast_df['ca_forecast'],
    name='Prévision',
    marker=dict(color='#34C6D8')
))

fig_bar.update_layout(
    title="📊 Distribution par mois",
    xaxis_title="Mois",
    yaxis_title="CA (€)",
    template="plotly_white",
    title_x=0.5,
    barmode='group',
    height=400
)
fig_bar.update_yaxes(tickformat=",.0f")

# Afficher les graphiques selon la sélection
if chart_type == "Courbe avec aire":
    st.plotly_chart(fig_combined, use_container_width=True)
elif chart_type == "Barres":
    st.plotly_chart(fig_bar, use_container_width=True)
else:  # "Les deux"
    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.plotly_chart(fig_combined, use_container_width=True)
    with col_chart2:
        st.plotly_chart(fig_bar, use_container_width=True)

# Analyse saisonnière avec heatmap
st.subheader("🌡️ Analyse de la saisonnalité")
historical_df['year'] = historical_df['month_date'].dt.year
historical_df['month_num'] = historical_df['month_date'].dt.month

# Créer une matrice pour la heatmap
heatmap_data = historical_df.pivot_table(
    values='ca_brut', 
    index='year', 
    columns='month_num', 
    aggfunc='mean'
)

# Ajouter les prévisions comme "année future"
forecast_df['year'] = 2012  # Année des prévisions
forecast_df['month_num'] = forecast_df['month_date'].dt.month
forecast_row = dict(zip(forecast_df['month_num'], forecast_df['ca_forecast']))
heatmap_data.loc[2012] = pd.Series(forecast_row)

fig_heatmap = go.Figure(data=go.Heatmap(
    z=heatmap_data.values,
    x=['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun', 'Jul', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc'][:heatmap_data.shape[1]],
    y=heatmap_data.index,
    colorscale='Blues',
    hoverongaps=False,
    colorbar=dict(title="CA (€)")
))

fig_heatmap.update_layout(
    title="📅 Saisonnalité: CA par mois et année",
    xaxis_title="Mois",
    yaxis_title="Année",
    height=350
)
st.plotly_chart(fig_heatmap, use_container_width=True)

# Tableau amélioré avec variations
st.subheader("📋 Prévisions détaillées")

# Ajouter variations et code couleur
forecast_display = forecast_df.copy()
forecast_display['variation_previous'] = forecast_display['ca_forecast'].diff()
forecast_display['variation_pct'] = forecast_display['ca_forecast'].pct_change() * 100

# Formater pour affichage
forecast_display_formatted = forecast_display.copy()
forecast_display_formatted['month_date'] = forecast_display_formatted['month_date'].dt.strftime('%Y-%m')
forecast_display_formatted['ca_forecast'] = forecast_display_formatted['ca_forecast'].apply(lambda x: f"{x:,.0f} €")
forecast_display_formatted['variation_previous'] = forecast_display_formatted['variation_previous'].apply(
    lambda x: f"{x:+,.0f} €" if pd.notna(x) else "-"
)
forecast_display_formatted['variation_pct'] = forecast_display_formatted['variation_pct'].apply(
    lambda x: f"{x:+.2f}%" if pd.notna(x) else "-"
)

# Créer le dataframe à afficher
cols_to_display = ['month_date', 'ca_forecast', 'variation_previous', 'variation_pct']
display_df = forecast_display_formatted[cols_to_display].copy()
display_df.columns = ['Mois', 'CA Prévisionné', 'Variation (€)', 'Variation (%)']

# Style du tableau avec code couleur
def color_variation(val):
    if val == '-':
        return ''
    try:
        num = float(val.strip('%').replace('+', ''))
        if num > 0:
            return 'color: green; font-weight: bold;'
        elif num < 0:
            return 'color: red; font-weight: bold;'
    except:
        pass
    return ''

styled_df = display_df.style.map(color_variation, subset=['Variation (%)'])
st.dataframe(styled_df, use_container_width=True)

# Tableau détaillé dans un expander
with st.expander("Tableau complet avec features"):
    st.dataframe(forecast_df)

# Option de téléchargement
st.subheader("⬇️ Téléchargement")
download_col1, download_col2 = st.columns(2)

with download_col1:
    st.download_button(
        label="📥 Télécharger les prévisions (CSV)",
        data=forecast_df.to_csv(index=False).encode('utf-8'),
        file_name="ca_forecast_6_months.csv",
        mime="text/csv"
    )

with download_col2:
    # Exporter le rapport complet
    report_data = forecast_display_formatted[cols_to_display].copy()
    st.download_button(
        label="📊 Télécharger le rapport (CSV)",
        data=report_data.to_csv(index=False).encode('utf-8'),
        file_name="forecast_report.csv",
        mime="text/csv"
    )
