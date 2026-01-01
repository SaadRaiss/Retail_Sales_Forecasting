# Retail Sales Forecasting

Un projet complet de prévision des ventes au détail combinant ETL, Machine Learning et une interface web interactive avec Streamlit.

## 📋 Structure du Projet

```
Retail_Sales_Forecasting/
├── data/
│   ├── raw/                              # Données brutes
│   │   └── online_retail.csv
│   ├── staging/                          # Données transformées
│   │   └── online_retail_prepared.csv
│   ├── regression/                       # Données pour modèle ML
│   │   └── monthly_ca_regression.csv
│   └── forecast/                         # Résultats des prévisions
│       └── ca_forecast_6_months.csv
├── etl/                                  # Scripts ETL
│   ├── load_prepare_data.py              # Préparation des données
│   ├── load_dim_country.py               # Chargement dimension pays
│   ├── load_dim_date.py                  # Chargement dimension date
│   ├── load_dim_product.py               # Chargement dimension produit
│   └── load_fact_sales.py                # Chargement faits ventes
├── ml/                                   # Modèles machine learning
│   ├── prepare_monthly_dataset.py        # Préparation données mensuelles
│   ├── regression_linear_baseline.py     # Baseline linéaire
│   ├── regression_with_seasonality.py    # Régression + saisonnalité
│   ├── regression_with_cyclical_seasonality.py  # Régression cyclique
│   └── forecast_6_months.py              # Génération prévisions 6 mois
├── forecast_UI/                          # Interface Streamlit
│   └── streamlit_forecast_app.py         # Dashbaord interactif
├── .env                                  # Variables d'environnement (⚠️ Non commité)
├── .env.example                          # Template de configuration
├── .gitignore                            # Fichiers ignorés par Git
├── requirements.txt                      # Dépendances Python
├── Dockerfile                            # Configuration Docker
├── docker-compose.yml                    # Orchestration Docker
├── README.md                             # Ce fichier
└── Report.pbix                           # Rapport Power BI
```

## 🚀 Installation et Démarrage

### Prérequis

- Python 3.11+
- Docker et Docker Compose (optionnel)
- pip ou conda

### 1. Cloner le projet

```bash
git clone <repository-url>
cd Retail_Sales_Forecasting
```

### 2. Installation locale (sans Docker)

#### Créer un environnement virtuel

```bash
# Avec venv
python -m venv venv
source venv/bin/activate  # Sur Linux/Mac
# OU
venv\Scripts\activate  # Sur Windows
```

#### Installer les dépendances

```bash
pip install -r requirements.txt
```

#### Lancer l'interface Streamlit

```bash
streamlit run forecast_UI/streamlit_forecast_app.py
```

L'app sera accessible à **http://localhost:8501**

### 3. Installation avec Docker

```bash
docker-compose up --build
```

L'app sera accessible à **http://localhost:8501**

Pour arrêter :
```bash
docker-compose down
```

## 🎯 Interface Streamlit

L'interface web offre :

- **📊 Métriques de performance** : R², RMSE, MAE, MAPE du modèle
- **📈 Graphique combiné** : Historique + Prévisions avec zone d'incertitude
- **🎛️ Contrôles interactifs** : 
  - Sélection de plage de dates
  - Choix du type de visualisation (Courbe, Barres, Les deux)
- **🌡️ Analyse de saisonnalité** : Heatmap des patterns mensuels
- **📋 Tableau détaillé** : Variations mois/mois avec code couleur
- **⬇️ Téléchargement** : Export CSV des prévisions

Accès : **http://localhost:8501**

## 🔧 Pipeline Machine Learning

### 1. Préparation des données

```bash
python ml/prepare_monthly_dataset.py
```

### 2. Entraînement des modèles

```bash
# Baseline linéaire
python ml/regression_linear_baseline.py

# Avec saisonnalité
python ml/regression_with_seasonality.py

# Avec saisonnalité cyclique (recommandé)
python ml/regression_with_cyclical_seasonality.py
```

### 3. Génération des prévisions

```bash
python ml/forecast_6_months.py
```

Génère : `data/forecast/ca_forecast_6_months.csv`

## � Docker

### Build et lancement

```bash
# Build l'image et démarre les conteneurs
docker-compose up --build

# Démarre les conteneurs (sans rebuild)
docker-compose up

# Arrête les conteneurs
docker-compose down
```

### Configuration Docker

- **Dockerfile** : Image Python 3.11 slim + dépendances
- **docker-compose.yml** : Service Streamlit sur port 8501
- **Volumes** : `data/` et `forecast_UI/` montés pour développement rapide

Parfait pour le déploiement sur Heroku, AWS, GCP, etc.

## 📦 Dépendances Principales

- **streamlit** : Framework web interactif
- **pandas** : Manipulation de données
- **plotly** : Visualisations interactives
- **scikit-learn** : Machine Learning et métriques
- **numpy** : Calculs numériques
- **scipy** : Calculs scientifiques

Voir `requirements.txt` pour la liste complète.

## 🔒 Sécurité

- **Ne JAMAIS** commiter le fichier `.env` contenant les identifiants
- Utilisez `.env.example` comme template pour les nouveaux contributeurs
- Ne versionnez jamais les données sensibles

1. Créez une branche : `git checkout -b feature/ma-feature`
2. Commitez vos changements : `git commit -m "Description"`
3. Poussez : `git push origin feature/ma-feature`
4. Créez une Pull Request

## 📄 License

MIT license

## 👤 Auteur

Projet de Retail Sales Forecasting

## 📞 Support

Pour toute question, veuillez ouvrir une issue sur le repository.
