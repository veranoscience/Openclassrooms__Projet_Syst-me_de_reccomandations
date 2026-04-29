# Résumé des choix — EDA et Fusion des données

## 1. Sources de données

### Datasets utilisés
| Fichier | Rôle |
|---|---|
| `yield.csv` | Source principale — rendement par culture, pays, année (FAO) |
| `pesticides.csv` | Usage des pesticides en tonnes par pays et année |
| `rainfall.csv` | Pluviométrie moyenne annuelle par pays |
| `temp.csv` | Température moyenne par pays et année |

### Dataset écarté
`crop_yield.csv` a été écarté car il s'agit d'un dataset synthétique (1 000 000 lignes générées artificiellement) avec des régions fictives (North/South/East/West) et des valeurs de rendement négatives — incompatibles avec une prédiction agronomique réelle.

### Dataset de référence
`yield_df.csv` a été utilisé uniquement comme référence de contrôle pour valider notre fusion. Il ne fait pas partie du pipeline.

---

## 2. Stratégie de fusion

### Clés de jointure
La fusion repose sur deux clés communes à toutes les sources : **`Area` (pays) + `Year` (année)**.

### Type de jointure : INNER JOIN
Choix justifié par le besoin d'un dataset complet sans valeurs manquantes pour l'entraînement des modèles. Le LEFT JOIN aurait conservé des lignes avec NaN sur les variables climatiques, inutilisables sans imputation.

**Impact :** réduction de 212 à ~101 pays, période restreinte à 1990–2013 (intersection commune des 4 sources).

### Prétraitements avant fusion
| Source | Problème | Solution |
|---|---|---|
| `rainfall.csv` | Colonne ` Area` avec espace | `str.strip()` |
| `rainfall.csv` | Colonne rainfall en `object` | `pd.to_numeric()` |
| `temp.csv` | Noms de colonnes en minuscules | `rename()` |
| `temp.csv` | Plusieurs mesures par station météo (~44 par pays) | `groupby().agg('mean')` — moyenne nationale |

---

## 3. Nettoyage du dataset consolidé

| Décision | Justification |
|---|---|
| Suppression des doublons | Aucun trouvé — vérification documentée |
| Filtre `hg/ha_yield > 0` | Rendement nul n'a pas de sens agronomique |
| Suppression des 6 NaN sur `rainfall` | 0.05% des données — négligeable, suppression préférable à l'imputation |
| Transformation `log1p(hg/ha_yield)` | Skewness 2.08 → -0.22 après transformation — normalise la distribution du target |

---

## 4. Variables clés identifiées

| Variable | Type | Rôle |
|---|---|---|
| `hg/ha_yield` | Target | Rendement agricole en hectogrammes par hectare |
| `hg/ha_yield_log` | Target transformé | `log1p(hg/ha_yield)` — utilisé pour l'entraînement |
| `Area` | Catégorielle | Pays — encodage nécessaire avant ML |
| `Item` | Catégorielle | Culture (Maize, Wheat, etc.) — encodage nécessaire |
| `Year` | Numérique | Année — capture les tendances temporelles |
| `pesticides_tonnes` | Numérique | Usage pesticides — corrélation positive avec le rendement |
| `average_rain_fall_mm_per_year` | Numérique | Pluviométrie — corrélation modérée |
| `avg_temp` | Numérique | Température — corrélation négative faible (-0.11), conservée car sens agronomique fort |

---

## 5. Dataset consolidé final

- **Fichier :** `data/consolidated_dataset.csv`
- **Lignes :** 13 130
- **Colonnes :** 8 (Area, Item, Year, hg/ha_yield, pesticides_tonnes, average_rain_fall_mm_per_year, avg_temp, hg/ha_yield_log)
- **Valeurs manquantes :** 0
- **Période :** 1990–2013
- **Pays :** ~101
- **Cultures :** 10
