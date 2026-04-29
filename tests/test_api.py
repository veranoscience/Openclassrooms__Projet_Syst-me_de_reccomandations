from fastapi.testclient import TestClient
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, '..'))

from api.main import app

client = TestClient(app)

# Tests endpoint racine
def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "Bienvenue sur l'API de Prédiction de Rendement Agricole" in response.json().get("message", "")


# Tests endpoint de prédiction
def test_predict_valid_input():
    payload = {
        "area": "France",
        "item": "Wheat",
        "pesticides_tonnes": 5000.0,
        "average_rain_fall_mm_per_year": 650.0,
        "avg_temp": 12.5
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    result = response.json()
    assert "yield_t_ha" in result
    assert "yield_hg_ha" in result
    assert result["yield_t_ha"] > 0

# Test endpoint de prédicition avce pays inconnu
def test_predict_unknown_area():
    payload = {
        "area": "PaysInconnu",
        "item": "Wheat",
        "pesticides_tonnes": 5000.0,
        "average_rain_fall_mm_per_year": 650.0,
        "avg_temp": 12.5
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 400

# Test endpoint de prédicition avec culture inconnue
def test_predict_unknown_item():
    payload = {
        "area": "France",
        "item": "CultureInconnue",
        "pesticides_tonnes": 5000.0,
        "average_rain_fall_mm_per_year": 650.0,
        "avg_temp": 12.5
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 400

# Tests endpoint de recommandation
def test_recommend_valid_input():
    payload = {
        "area": "France",
        "pesticides_tonnes": 5000.0,
        "average_rain_fall_mm_per_year": 650.0,
        "avg_temp": 12.5
    }
    response = client.post("/recommendation", json=payload)
    assert response.status_code == 200
    result = response.json()
    assert len(result) == 10
    assert result[0]["yield_t_ha"] >= result[-1]["yield_t_ha"]


# Test valeurs de sortie cohérentes
def test_predict_output_values():
    payload = {
        "area": "France",
        "item": "Wheat",
        "pesticides_tonnes": 5000.0,
        "average_rain_fall_mm_per_year": 650.0,
        "avg_temp": 12.5
    }
    response = client.post("/predict", json=payload)
    result = response.json()
    assert abs(result["yield_hg_ha"] / 10000 - result["yield_t_ha"]) < 0.01