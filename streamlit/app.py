import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import requests
from PIL import Image
import os

API_URL = "http://127.0.0.1:8000"

# Configuration de Streamlit
st.set_page_config(page_title="Prédiction de Rendement Agricole", layout="wide")

logo = Image.open(os.path.join(os.path.dirname(__file__), "logo.png"))
st.sidebar.image(logo, use_container_width=True)

st.title("Prédiction de Rendement Agricole")
st.markdown("*Outil d'aide à la décision pour les agriculteurs*")
st.markdown("---")

# Listes déroulantes pour la sélection des paramètres
pays = [
    'Albania', 'Algeria', 'Angola', 'Argentina', 'Armenia', 'Australia',
    'Austria', 'Azerbaijan', 'Bahamas', 'Belarus', 'Belgium', 'Bolivia',
    'Brazil', 'Bulgaria', 'Cameroon', 'Canada', 'Chile', 'China',
    'Colombia', 'Croatia', 'Denmark', 'Ecuador', 'Egypt', 'Estonia',
    'Ethiopia', 'Finland', 'France', 'Germany', 'Ghana', 'Greece',
    'Guatemala', 'Hungary', 'India', 'Indonesia', 'Iran', 'Iraq',
    'Ireland', 'Israel', 'Italy', 'Japan', 'Jordan', 'Kazakhstan',
    'Kenya', 'Latvia', 'Lithuania', 'Luxembourg', 'Madagascar', 'Malaysia',
    'Mali', 'Mexico', 'Morocco', 'Mozambique', 'Netherlands', 'New Zealand',
    'Nigeria', 'Norway', 'Pakistan', 'Peru', 'Philippines', 'Poland',
    'Portugal', 'Romania', 'Russia', 'Rwanda', 'Saudi Arabia', 'Senegal',
    'Serbia', 'Slovakia', 'Slovenia', 'South Africa', 'Spain', 'Sudan',
    'Sweden', 'Switzerland', 'Thailand', 'Tunisia', 'Turkey', 'Uganda',
    'Ukraine', 'United Kingdom', 'United States of America', 'Uruguay',
    'Venezuela', 'Vietnam', 'Zambia', 'Zimbabwe'
]

cultures = [ 'Cassava', 'Maize', 'Plantains and others', 'Potatoes',
    'Rice, paddy', 'Sorghum', 'Soybeans', 'Sweet potatoes', 'Wheat', 'Yams'
]

# Prix moyens mondiaux (€/tonne) 
prix_cultures = {
    'Maize'          : 180,
    'Wheat'          : 550,
    'Rice, paddy'    : 340,
    'Potatoes'       : 23,
    'Soybeans'       : 530,
    'Cassava'        : 400,
    'Sorghum'        : 150,
    'Sweet potatoes' : 1800,
    'Yams'           : 850,
    'Plantains and others': 600,
}

# Sidebar
st.sidebar.header("Mode d'analyse")
mode = st.sidebar.radio("Mode", ["Prédiction", "Recommandation"])
st.sidebar.markdown("---")
st.sidebar.info("Renseignez les conditions de votre parcelle dans la zone centrale puis cliquez sur **Lancer l'analyse**.")

# Formulaire central 
st.subheader("Conditions de votre parcelle")

col1, col2 = st.columns(2)

with col1:
    area = st.selectbox("Pays", pays, index=pays.index("France"))
    rainfall = st.number_input("Précipitations annuelles (mm/an)", 
                                min_value=50, max_value=3300, value=650)
    pesticides = st.number_input("Pesticides utilisés (tonnes)", 
                                  min_value=0.0, max_value=10000.0, value=500.0)
    avg_temp = st.number_input("Température moyenne annuelle (°C)", 
                                min_value=1.0, max_value=35.0, value=15.0)
    
with col2:
    if mode == "Prédiction":
        item = st.selectbox("Culture", cultures)

st.markdown("---")
btn = st.button("Lancer l'analyse", type="primary", use_container_width=True)

#Mode Prédiction 
if mode == "Prédiction" and btn:
    payload = {
        "area": area,
        "item": item,
        "average_rain_fall_mm_per_year": float(rainfall),
        "pesticides_tonnes": float(pesticides),
        "avg_temp": float(avg_temp)
    }
    try:
        response = requests.post(f"{API_URL}/predict", json=payload)
        result   = response.json()
        
        prix = prix_cultures.get(item, 200)
        profit_ha = round(result['yield_t_ha'] * prix, 0)

        st.subheader(f"Résultat — {item} en {area}")
        col1, col2, col3 = st.columns(3)
        col1.metric("Rendement estimé", f"{result['yield_t_ha']:.2f} t/ha")
        col2.metric("Rendement estimé", f"{result['yield_hg_ha']:,.0f} hg/ha")
        col3.metric("Profitabilité estimée", f"{profit_ha:,} €/ha")
        st.info("Précision du modèle : erreur moyenne ±1.5 t/ha")

    except Exception as e:
        st.error(f"Erreur API : {e}")

# Mode Recommandation 
elif mode == "Recommandation" and btn:
    payload = {
        "area": area,
        "average_rain_fall_mm_per_year": float(rainfall),
        "pesticides_tonnes": float(pesticides),
        "avg_temp": float(avg_temp)
    }
    try:
        response = requests.post(f"{API_URL}/recommendation", json=payload)
        results  = response.json()

        st.subheader(f"Cultures recommandées pour {area}")

        # Tableau
        df_results = pd.DataFrame(results)[['crop', 'yield_t_ha']]
        df_results.columns = ['Culture', 'Rendement (t/ha)']
        # Ajout profitabilité
        df_results['Prix (€/t)']   = df_results['Culture'].map(prix_cultures)
        df_results['Revenu (€/ha)'] = (df_results['Rendement (t/ha)'] * df_results['Prix (€/t)']).round(0).astype(int)
        
        # Trier par revenu décroissant
        df_results = df_results.sort_values('Revenu (€/ha)', ascending=False).reset_index(drop=True)
        df_results.index = range(1, len(df_results) + 1)
        st.dataframe(df_results, use_container_width=True)
        
        # Graphique trié par revenu
        col_graph, _ = st.columns([2, 1])
        with col_graph:
            fig, ax = plt.subplots(figsize=(6, 3))
            ax.barh(df_results['Culture'], df_results['Revenu (€/ha)'],
            color='steelblue', edgecolor='white')
            ax.set_xlabel('Revenu estimé (€/ha)')
            ax.set_title(f'Rentabilité par culture — {area}', fontweight='bold')
            ax.invert_yaxis()
            plt.tight_layout()
            st.pyplot(fig)
            
        best = df_results.iloc[0]
        st.success(f"Culture la plus rentable : **{best['Culture']}** — **{best['Revenu (€/ha)']:,} €/ha** ({best['Rendement (t/ha)']:.2f} t/ha)")
    except Exception as e:
        st.error(f"Erreur API : {e}")
