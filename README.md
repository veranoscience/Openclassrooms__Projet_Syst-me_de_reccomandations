# Crop Yield Advisor 

Système de prédiction et recommandation de rendement agricole basé sur le Machine Learning.

## Contexte

Ce projet MLOps prédit le rendement agricole (en t/ha) pour 10 cultures dans 101 pays, à partir de données climatiques et d'utilisation de pesticides (FAO, 1990–2013). Il expose un modèle Random Forest via une API REST et une interface web destinée aux agriculteurs.

## Fonctionnalités

- **Prédiction** : rendement estimé pour une culture, un pays et des conditions données
- **Recommandation** : classement des 10 cultures par rendement prédit pour un contexte donné
- **Interface web** : application Streamlit avec affichage de la rentabilité estimée (€/ha)
- **Pipeline CI/CD** : tests automatisés + build et push Docker via GitHub Actions

## Architecture

```
src/                        ← Données brutes FAO (4 CSV)
data/
  consolidated_dataset.csv  ← Dataset fusionné (13 130 lignes)
notebooks/
  01_EDA_fusion.ipynb       ← Exploration et fusion des données
  02_modélisation.ipynb     ← Entraînement, MLflow, sélection du modèle
models/
  best_random_forest_model.pkl
  label_encoder_area.pkl
  label_encoder_item.pkl
api/
  main.py                   ← FastAPI — endpoints /predict et /recommendation
  requirements.txt
  Dockerfile
streamlit/
  app.py                    ← Interface agriculteur
  requirements.txt
tests/
  test_api.py               ← Tests unitaires pytest
reports/
  decisions_fusion.md       ← Résumé des choix EDA)
.github/workflows/ci.yml    ← Pipeline CI/CD
```

## Installation locale

### Prérequis

- Python 3.11
- Docker (optionnel)

### API FastAPI

```bash
cd api
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Documentation interactive : http://127.0.0.1:8000/docs

### Interface Streamlit

```bash
cd streamlit
pip install -r streamlit/requirements.txt
streamlit run app.py
```

### Avec Docker

```bash
docker pull <docker_username>/crop-yield-api:latest
docker run -p 8000:8000 <docker_username>/crop-yield-api:latest
```

## Endpoints API

### `POST /predict`

Prédit le rendement pour une culture donnée.

```json
{
  "area": "France",
  "item": "Wheat",
  "pesticides_tonnes": 84000,
  "average_rain_fall_mm_per_year": 640,
  "avg_temp": 11.5
}
```

Réponse :
```json
{
  "crop": "Wheat",
  "yield_hg_ha": 68420.5,
  "yield_t_ha": 6.84
}
```

### `POST /recommendation`

Retourne les 10 cultures classées par rendement prédit.

```json
{
  "area": "France",
  "pesticides_tonnes": 84000,
  "average_rain_fall_mm_per_year": 640,
  "avg_temp": 11.5
}
```

## Tests

```bash
pytest tests/test_api.py -v
```

## CI/CD

Le pipeline GitHub Actions déclenché sur `push` vers `main` :
1. Lance les tests pytest
2. Build et push l'image Docker sur Docker Hub (si les tests passent)

