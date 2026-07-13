# 🌀 Prédiction de Churn — Du Notebook à l'API déployée

Projet de démonstration MLOps : un modèle de prédiction de **churn client** est transformé en **application déployée**, conteneurisée et lancée en une seule commande.

> Le modèle est **déjà entraîné** et fourni (`model/`). Ce repo se concentre sur le **déploiement** : sérialisation, API REST, conteneurisation, interface utilisateur.

---

## 🎯 Objectifs du projet

- Sérialiser un modèle scikit-learn / XGBoost et le charger hors du notebook
- Définir des contrats de données robustes avec **Pydantic**
- Exposer le modèle via une **API REST** avec **FastAPI**
- Conteneuriser l'application avec **Docker**
- Fournir une interface utilisateur avec **Streamlit**
- Orchestrer l'ensemble avec **Docker Compose**

---

## ✅ Prérequis

- **Docker Desktop** installé et démarré → vérifier avec `docker run hello-world`
- **Python 3.12+**
- **uv** — gestionnaire de paquets Python ([guide d'installation](docs/GUIDE_GESTIONNAIRE_PAQUETS_ET_UV.md))

Vérification rapide de l'environnement :

```bash
bash scripts/check_setup.sh
```

> Toutes les commandes Python de ce projet passent par **uv**. Voir le [guide gestionnaire de paquets et uv](docs/GUIDE_GESTIONNAIRE_PAQUETS_ET_UV.md) pour l'installation, les concepts et le cheat sheet.

---

## ⚙️ Configuration

Copier le template de variables d'environnement :

```bash
cp .env.example .env
```

Variables disponibles (voir [`.env.example`](.env.example)) :

| Variable | Défaut | Rôle |
|---|---|---|
| `ENVIRONMENT` | `development` | Environnement d'exécution |
| `MODEL_DIR` | `model` | Chemin vers les artefacts ML |
| `API_HOST` | `127.0.0.1` | Hôte d'écoute de l'API |
| `API_PORT` | `8000` | Port de l'API |
| `API_URL` | `http://localhost:8000` | URL appelée par Streamlit |

Le fichier `.env` est **local et gitignoré** — ne jamais le committer. La configuration est chargée par [`src/settings.py`](src/settings.py).

---

## 🚀 Démarrage rapide

### Option 1 — En local

```bash
# Configuration (première fois)
cp .env.example .env

# Test rapide du modèle (sans API)
uv sync --group api
uv run python src/predict.py

# 1) API (API_HOST et API_PORT lus depuis .env)
uv run uvicorn src.api:app --reload --host 127.0.0.1 --port 8000
# Docs interactives : http://localhost:8000/docs

# 2) Interface (dans un autre terminal)
uv sync --group api --group ui
uv run streamlit run src/app_streamlit.py
# Interface : http://localhost:8501
```

### Option 2 — Tout en conteneurs

```bash
docker compose up --build
```

- API : http://localhost:8000/docs
- Interface : http://localhost:8501

---

## 📋 Contrat de l'API

- `GET /health` → `{"status": "ok"}`
- `POST /predict` → corps JSON = **caractéristiques brutes Telco** (format CSV, voir `data/sample_client.json`)
  → réponse validée Pydantic : `{"churn": "yes|no", "proba": 0.0-1.0}`

Le feature engineering (`OptionalServicesCount`, `ChargeDrift`, etc.) est appliqué **côté serveur** par `src/features.py` — l'appelant n'envoie que les colonnes brutes.

Exemple curl :

```bash
curl -s -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d @data/sample_client.json
```

---

## 🧪 Tests

```bash
uv sync --group dev --group api
uv run pytest
```

- `tests/test_features.py` — feature engineering inference
- `tests/test_api.py` — contrats entrée/sortie de l'API

---

## 📂 Structure

```
.env.example      template de configuration (à copier en .env)
model/            artefacts fournis (churn_model.pkl, preprocessor.pkl, metadata.json)
data/             dataset Telco + sample_client.json
src/              settings.py · predict.py · features.py · schemas.py · api.py · app_streamlit.py
tests/            test_features.py · test_api.py (contrats entrée/sortie)
docker/           Dockerfile.api · Dockerfile.streamlit
docs/             GUIDE_GESTIONNAIRE_PAQUETS_ET_UV.md
notebooks/        train_churn_model.ipynb (entraînement, EDA, calibration, sauvegarde des artefacts)
pyproject.toml    dépendances Python (groupes api / ui / dev)
uv.lock           versions verrouillées
```

---

## 🎓 Et après ?

Ce repo s'arrête au déploiement **local**. La suite — déploiement **cloud**, **CI/CD**, **monitoring & détection de drift**, suivi des expériences avec **MLflow**, versioning des données avec **DVC** — est couverte par le **bootcamp MLOps complet**.

© Projet pédagogique de prédiction de churn — MLOps.
