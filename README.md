# Retail Sales Forecasting

Un projet de prévision des ventes au détail utilisant ETL (Extract, Transform, Load) et machine learning.

## 📋 Structure du Projet

```
Retail_Sales_Forecasting/
├── data/
│   ├── raw/                          # Données brutes
│   │   └── online_retail.csv
│   └── staging/                      # Données transformées
│       └── online_retail_prepared.csv
├── etl/                              # Scripts ETL
│   ├── load_prepare_data.py          # Préparation des données
│   ├── load_dim_country.py           # Chargement dimension pays
│   ├── load_dim_date.py              # Chargement dimension date
│   ├── load_dim_product.py           # Chargement dimension produit
│   └── load_fact_sales.py            # Chargement faits ventes
├── ml/                               # Modèles machine learning
├── warehouse/                        # Schémas data warehouse
├── .env                              # Variables d'environnement (⚠️ Non commité)
├── .env.example                      # Template de configuration
├── .gitignore                        # Fichiers ignorés par Git
└── README.md                         # Ce fichier
```

## 🚀 Installation

### Prérequis

- Python 3.8+
- PostgreSQL 12+
- pip ou conda

### 1. Cloner le projet

```bash
git clone <repository-url>
cd Retail_Sales_Forecasting
```

### 2. Créer un environnement virtuel

```bash
# Avec venv
python -m venv venv
source venv/bin/activate  # Sur Linux/Mac
# OU
venv\Scripts\activate  # Sur Windows
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

```bash
# Copier le fichier template
cp .env.example .env

# Éditer .env avec vos paramètres de connexion PostgreSQL
# DB_NAME=retail_dw
# DB_USER=postgres
# DB_PASSWORD=votre_mot_de_passe
# DB_HOST=localhost
# DB_PORT=5432
```

⚠️ **IMPORTANT** : Le fichier `.env` est ignoré par Git et ne sera jamais commité. Gardez-le confidentiel !

## 📊 Utilisation

### Pipeline ETL

Exécutez les scripts dans cet ordre :

```bash
# 1. Préparation des données
python etl/load_prepare_data.py

# 2. Chargement des dimensions
python etl/load_dim_country.py
python etl/load_dim_date.py
python etl/load_dim_product.py

# 3. Chargement des faits
python etl/load_fact_sales.py
```

### Machine Learning

```bash
python ml/train_model.py
python ml/predict.py
```

## 🔒 Sécurité

- **Ne JAMAIS** commiter le fichier `.env` contenant les mots de passe
- Utilisez `.env.example` comme template pour les nouveaux contributeurs
- Les identifiants sont chargés via variables d'environnement avec `python-dotenv`

## 📦 Dépendances Principales

- **pandas** : Manipulation de données
- **sqlalchemy** : ORM et gestion de bases de données
- **psycopg2** : Driver PostgreSQL
- **python-dotenv** : Chargement des variables d'environnement

Voir `requirements.txt` pour la liste complète.

## 📝 Structure des Données

### Tables Dimensions

- **dim_country** : Liste des pays avec codes ISO
- **dim_date** : Calendrier avec année, mois, trimestre
- **dim_product** : Catalogue produits avec catégories

### Table Faits

- **fact_sales** : Transactions de vente avec références aux dimensions

## 🤝 Contribution

1. Créez une branche : `git checkout -b feature/ma-feature`
2. Commitez vos changements : `git commit -m "Description"`
3. Poussez : `git push origin feature/ma-feature`
4. Créez une Pull Request

## 📄 License

À spécifier

## 👤 Auteur

Projet de Retail Sales Forecasting

## 📞 Support

Pour toute question, veuillez ouvrir une issue sur le repository.
