#!/bin/bash
# Script de lancement rapide pour Linux/Mac

echo "======================================================"
echo "🎓 LANCEMENT DE L'APPLICATION"
echo "======================================================"
echo ""

# Vérifier si Python est installé
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 n'est pas installé"
    echo "Installez Python depuis https://python.org"
    exit 1
fi

# Vérifier si les dépendances sont installées
if ! python3 -c "import flask" &> /dev/null; then
    echo "📦 Installation des dépendances..."
    pip3 install -r requirements.txt
fi

# Lancer l'application
echo "🚀 Démarrage de l'application..."
python3 run.py
