# Guide — Gestionnaire de paquets et environnements Python avec uv

Ce document est un guide pour comprendre les gestionnaires de paquets Python, les environnements virtuels, et utiliser **uv** au quotidien — en particulier en contexte MLOps.

---

## 1. Pourquoi un gestionnaire de paquets ?

En MLOps (comme en développement Python en général), tu travailles avec des **bibliothèques tierces** : pandas, scikit-learn, FastAPI, etc. Chaque bibliothèque a une version, et dépend elle-même d'autres bibliothèques.

Sans outil dédié, tu te retrouves vite face au problème classique :

> « Ça marche sur ma machine, mais pas chez mon collègue ni en production. »

Un **gestionnaire de paquets** sert à :

1. **Isoler** les dépendances d'un projet des autres projets et du système
2. **Déclarer** explicitement ce dont le projet a besoin
3. **Figer** les versions pour que tout le monde installe la même chose
4. **Reproduire** le même environnement en local, en CI et en production

### Vocabulaire minimal

| Terme | Signification |
|---|---|
| **Paquet (package)** | Une bibliothèque Python installable (ex. `pandas`, `fastapi`) |
| **Dépendance** | Un paquet requis par ton projet (directement ou via un autre paquet) |
| **Environnement** | Un espace isolé avec Python + un ensemble de paquets installés |
| **Lockfile** | Fichier qui fige les versions exactes de toutes les dépendances |

---

## 2. C'est quoi un environnement virtuel ?

Ton ordinateur a un **Python système** (celui installé par macOS, Linux ou Windows). Si tu fais `pip install pandas` sans précaution, tu installes pandas **globalement** — pour tous les projets.

Le problème :

- Projet A a besoin de `pandas==2.0`
- Projet B a besoin de `pandas==2.3`
- Impossible d'avoir les deux en même temps dans le même environnement global

### La solution : l'environnement virtuel (venv)

Un **environnement virtuel** est une « boîte à outils » par projet :

```
Machine
├── Python système          ← ne pas toucher
├── Projet A/.venv/         ← pandas 2.0, scikit-learn 1.5
└── Projet B/.venv/         ← pandas 2.3, tensorflow 2.15
```

Chaque projet a son propre `.venv/` avec ses propres versions. Ils ne se marchent pas dessus.

**Bonne pratique :** un projet = un environnement virtuel. Ne jamais installer les deps d'un projet dans le Python système.

---

## 3. pip, poetry, uv — trois approches

Il existe plusieurs outils pour gérer paquets et environnements. Voici les trois les plus courants aujourd'hui :

| | **pip** | **poetry** | **uv** |
|---|---|---|---|
| Rôle | Installe des paquets | Gestion complète (deps + build + publish) | Gestion complète, orientée vitesse |
| Fichier de config | `requirements.txt` | `pyproject.toml` | `pyproject.toml` |
| Lockfile | rare / manuel | `poetry.lock` | `uv.lock` |
| Création du venv | manuelle (`python -m venv`) | automatique | automatique (`.venv/`) |
| Install des deps | `pip install -r ...` | `poetry install` | `uv sync` |
| Exécuter une commande | activer le venv puis lancer | `poetry run ...` | `uv run ...` |
| Ajouter une dep | éditer requirements + pip install | `poetry add ...` | `uv add ...` |
| Vitesse | lente | moyenne | très rapide (écrit en Rust) |
| Courbe d'apprentissage | simple | moyenne | simple |

### Comment choisir ?

- **pip** : partout, documentation abondante, mais pas de lockfile natif ni de gestion d'environnement intégrée. Adapté aux scripts simples ou aux projets legacy.
- **poetry** : standard moderne avec lockfile. Très répandu en entreprise. Un peu plus lent, courbe d'apprentissage légèrement plus haute.
- **uv** : le plus récent (2024+). Même philosophie que poetry (config moderne + lockfile) mais **beaucoup plus rapide**. Compatibilité croissante avec l'écosystème Python.

**En résumé :** si tu démarres un nouveau projet Python/MLOps en 2025+, **uv** est un excellent choix.

---

## 4. uv — qu'est-ce que c'est concrètement ?

**uv** est un gestionnaire de paquets et d'environnements Python, développé par [Astral](https://astral.sh) (les créateurs de Ruff). Il remplace dans un seul outil :

- `pip` (installation de paquets)
- `venv` / `virtualenv` (création d'environnements)
- une partie de ce que fait `poetry` ou `pip-tools` (résolution + lockfile)

### Les deux commandes à retenir

| Commande | Rôle | Équivalent poetry |
|---|---|---|
| `uv sync` | Crée/met à jour `.venv/` et installe les deps déclarées | `poetry install` |
| `uv run <cmd>` | Exécute une commande dans le venv du projet, sans l'activer | `poetry run <cmd>` |

**Pas de `uv install`** — c'est `uv sync` qui fait le travail.

uv lit un fichier **`pyproject.toml`** (standard Python moderne) et un **`uv.lock`** (versions exactes verrouillées). Compatible avec Docker, CI/CD, et les workflows MLOps.

---

## 5. Installation de uv

### macOS / Linux

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Redémarre le terminal, puis vérifie :

```bash
uv --version
```

Si la commande n'est pas trouvée, ajoute `~/.local/bin` à ton PATH :

```bash
export PATH="$HOME/.local/bin:$PATH"
# Ajoute cette ligne dans ~/.zshrc ou ~/.bashrc pour la rendre permanente
```

### Windows (PowerShell)

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Redémarre le terminal, puis :

```powershell
uv --version
```

### Windows (winget)

```powershell
winget install --id=astral-sh.uv -e
```

### Alternative (toutes plateformes)

```bash
pip install uv
# ou
python3 -m pip install uv
python3 -m uv --version   # si la commande uv seule ne marche pas
```

---

## 6. Fichiers et concepts clés

Quand tu initialises un projet avec uv, voici les fichiers que tu rencontres :

| Fichier / dossier | Rôle | À committer ? |
|---|---|---|
| `pyproject.toml` | Déclare le projet, Python requis, dépendances et groupes | Oui |
| `uv.lock` | Versions exactes de toutes les deps (directes + transitives) | Oui |
| `.python-version` | Pin la version Python du projet (ex. `3.12`) | Oui |
| `.venv/` | Environnement virtuel créé par `uv sync` | Non (gitignore) |

### Dependency groups (groupes de dépendances)

uv permet de séparer les deps par usage dans `pyproject.toml` :

```toml
[dependency-groups]
dev = ["pytest", "ruff", "ipython"]       # outils de dev / test
train = ["jupyter", "matplotlib"]          # entraînement / notebooks
```

En dev, tu installes plusieurs groupes :

```bash
uv sync --group dev --group train
```

En production (Docker, CI), tu n'installes que les deps **runtime** — pas les groupes `dev` ou `train`.

> **Exemple concret :** le projet qui contient ce guide utilise les groupes `api` (FastAPI, scikit-learn…) et `ui` (Streamlit). Voir le [README du projet](../README.md) pour les commandes spécifiques.

---

## 7. Cheat sheet — commandes essentielles

### Premier setup (clone d'un projet existant)

```bash
uv sync                    # installe les deps principales + crée .venv/
uv sync --group dev        # ajoute le groupe dev
uv sync --all-groups       # installe tous les groupes déclarés
```

### Exécuter des commandes

```bash
uv run python mon_script.py
uv run pytest
uv run jupyter lab
uv run uvicorn mon_app:app --reload --port 8000
```

Pas besoin d'activer le venv — `uv run` utilise automatiquement `.venv/`.

### Gérer les dépendances

```bash
uv add pandas                          # ajoute au projet (deps principales)
uv add pytest --group dev              # ajoute au groupe dev
uv remove pandas                       # retire un paquet
uv lock                                # régénère uv.lock
uv sync --frozen                       # mode strict : échoue si lock ≠ pyproject
```

### Python

```bash
uv python install 3.12                 # installe Python 3.12 via uv
uv python pin 3.12                     # écrit .python-version
```

### Correspondance pip / poetry → uv

| pip / poetry | uv |
|---|---|
| `pip install -r requirements.txt` | `uv sync` |
| `poetry install` | `uv sync` |
| `poetry install --with dev` | `uv sync --group dev` |
| `poetry run pytest` | `uv run pytest` |
| `poetry add requests` | `uv add requests` |
| `poetry lock` | `uv lock` |
| `python -m venv .venv && source .venv/bin/activate` | `uv sync` |

---

## 8. Workflow dev vs prod (MLOps)

```mermaid
flowchart LR
  subgraph dev [Developpement]
    add["uv add / uv remove"]
    sync["uv sync"]
    run["uv run ..."]
    add --> sync --> run
  end

  subgraph team [Equipe / CI]
    lock["uv.lock commité"]
    frozen["uv sync --frozen"]
    tests["tests + build"]
    lock --> frozen --> tests
  end

  subgraph prod [Production]
    docker["Image Docker"]
    runtime["Service deployé"]
    docker --> runtime
  end

  dev --> team --> prod
```

### En développement

- Itère librement : `uv add`, `uv remove`, teste avec `uv run`
- Le groupe `dev` contient pytest, ruff, jupyter…
- Le groupe `train` (si présent) contient les deps du notebook d'entraînement
- **Ne commit pas** tant que tu n'as pas validé — puis `uv lock` + commit

### En équipe / CI

- **`pyproject.toml` + `uv.lock` commités ensemble** — c'est le contrat de reproductibilité
- CI lance `uv sync --frozen` : si le lockfile est désynchronisé, le build échoue immédiatement
- Tout le monde installe exactement les mêmes versions

### En production (Docker, cloud)

- Image minimaliste : uniquement les deps **runtime** (pas de `dev`, pas de `train`)
- Docker avec uv :
  ```dockerfile
  COPY pyproject.toml uv.lock ./
  RUN uv sync --frozen --no-dev --no-install-project
  ```
- `--frozen` garantit que l'image correspond au lockfile validé en CI

### Cas particulier MLOps : versions ML épinglées

Les bibliothèques ML (scikit-learn, xgboost, numpy…) doivent souvent être **pinnées** (`==1.6.1`) car :

- Les modèles sérialisés (`.pkl`, `.joblib`) dépendent de la version exacte de la lib
- Un changement de version peut rendre un modèle **non chargeable**

Toujours pinner les libs liées aux artefacts ML en prod.

---

## 9. Pièges à éviter

1. **`pip install` manuel dans un `.venv` géré par uv**
   Ça désynchronise l'environnement du lockfile. Utilise toujours `uv add` / `uv remove`.

2. **Oublier de committer `uv.lock`**
   Sans lockfile, chaque personne (et chaque build CI/Docker) peut installer des versions différentes.

3. **`uv sync --group X` seul retire les autres deps du venv**
   `uv sync` synchronise l'environnement **exactement** avec ce que tu demandes. Si tu ne passes qu'un groupe, les paquets des autres groupes sont désinstallés. Passe tous les groupes dont tu as besoin :
   ```bash
   uv sync --group dev --group train   # pas seulement --group dev
   ```

4. **Versions ML non pinnées en prod**
   Un `scikit-learn>=1.6` peut installer 1.7 demain et casser le chargement de ton modèle `.pkl`. Pinner avec `==` en prod.

5. **Oublier `--frozen` en CI/prod**
   Sans `--frozen`, uv peut mettre à jour le lockfile silencieusement. En CI/prod, utilise toujours `uv sync --frozen`.

6. **Activer le venv manuellement alors que `uv run` suffit**
   `source .venv/bin/activate` fonctionne, mais `uv run` est plus sûr : tu es certain d'utiliser le bon environnement du projet.

---

## 10. Ressources

- [Documentation officielle uv](https://docs.astral.sh/uv/)
- [Guide Docker avec uv](https://docs.astral.sh/uv/guides/integration/docker/)
- [PEP 621 — pyproject.toml](https://peps.python.org/pep-0621/) (standard Python moderne)
- [PEP 735 — dependency groups](https://peps.python.org/pep-0735/)

Pour un exemple d'utilisation concrète de uv dans un projet MLOps (API + interface + Docker), voir le [README du projet](../README.md).
