import pickle
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import os

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_MODELS_DIR = os.path.join(_BASE_DIR, '..', 'models')

with open(os.path.join(_MODELS_DIR, 'best_random_forest_model.pkl'), 'rb') as f:
    model = pickle.load(f)

with open(os.path.join(_MODELS_DIR, 'label_encoder_area.pkl'), 'rb') as f:
    le_area = pickle.load(f)

with open(os.path.join(_MODELS_DIR, 'label_encoder_item.pkl'), 'rb') as f:
    le_item = pickle.load(f)

CROPS = list(le_item.classes_)
year_default = 2013

app = FastAPI(
    title="API de Prédiction de Rendement Agricole",
    description="Préditiction et recommandation de rendement agricole basé sur les données historiques de rendement et d'utilisation de pesticides de 1990 à 2013.",
    version="1.0.0" 
)

# Schémas de données
class PredictInput(BaseModel):
    area: str
    item: str
    pesticides_tonnes: float
    average_rain_fall_mm_per_year: float
    avg_temp: float

class RecommendationInput(BaseModel):
    area: str
    pesticides_tonnes: float
    average_rain_fall_mm_per_year: float
    avg_temp: float

class PredictOutput(BaseModel):
    crop: str
    yield_t_ha: float
    yield_hg_ha: float

# Fonction utilitaire pour faire les prédictions
def make_prediction(input_data: PredictInput) -> float:
    if input_data.area not in le_area.classes_:
        raise HTTPException(status_code=400, detail="Pays inconnu: {area}")
    if input_data.item not in le_item.classes_:
        raise HTTPException(status_code=400, detail="Culture inconnue: {item}")
    area_encoded = le_area.transform([input_data.area])[0]
    item_encoded = le_item.transform([input_data.item])[0]

    features = np.array([[area_encoded, item_encoded, year_default, input_data.pesticides_tonnes, input_data.average_rain_fall_mm_per_year, input_data.avg_temp]])
    pred_log  = model.predict(features)[0]
    pred_hgha = float(np.expm1(pred_log))
    return pred_hgha
   

@app.get("/")
def root():
    return {"message": "Bienvenue sur l'API de Prédiction de Rendement Agricole. Utilisez /predict pour obtenir des prédictions et /recommendation pour des recommandations de culture:" + ", ".join(CROPS)}

@app.post("/predict", response_model=PredictOutput)
def predict(input_data: PredictInput):
    yield_hg_ha = make_prediction(input_data)
    return PredictOutput(
        crop=input_data.item,
        yield_hg_ha = float(np.round(yield_hg_ha, 2)),
        yield_t_ha  = float(np.round(yield_hg_ha / 10000, 2))
    )

@app.post("/recommendation", response_model=List[PredictOutput])
def recommendation(input_data: RecommendationInput):
    results = []
    for crop in CROPS:
        try:
            yield_hg_ha = make_prediction(PredictInput(
                area=input_data.area,
                item=crop,
                pesticides_tonnes=input_data.pesticides_tonnes,
                average_rain_fall_mm_per_year=input_data.average_rain_fall_mm_per_year,
                avg_temp=input_data.avg_temp
            ))
            results.append(PredictOutput(
                crop=crop,
                yield_hg_ha=round(yield_hg_ha, 2),
                yield_t_ha=round(yield_hg_ha / 10000, 2)
            ))
        except HTTPException:
            continue
    results.sort(key=lambda x: x.yield_hg_ha, reverse=True)
    return results

