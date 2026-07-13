#!/usr/bin/env bash
# Vérifie que l'environnement est prêt pour le bootcamp (à lancer AVANT la Soirée 1).
echo "== Vérification de l'environnement bootcamp =="

if command -v docker >/dev/null 2>&1; then
  echo "✅ Docker installé : $(docker --version)"
  if docker run --rm hello-world >/dev/null 2>&1; then
    echo "✅ Docker fonctionne (hello-world OK)"
  else
    echo "❌ Docker installé mais ne tourne pas — démarre Docker Desktop."
  fi
else
  echo "❌ Docker manquant — installe Docker Desktop."
fi

if command -v python3 >/dev/null 2>&1; then
  echo "✅ Python installé : $(python3 --version)"
else
  echo "❌ Python3 manquant."
fi

if command -v uv >/dev/null 2>&1; then
  echo "✅ uv installé : $(uv --version)"
else
  echo "❌ uv manquant — vois docs/GUIDE_GESTIONNAIRE_PAQUETS_ET_UV.md pour l'installation."
fi

echo "== Fin de la vérification =="
