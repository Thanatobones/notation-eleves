#!/usr/bin/env python3
"""
Script de lancement standalone de l'application de gestion des notes
Ouvre automatiquement le navigateur et démarre le serveur
"""

import os
import sys
import webbrowser
import threading
import time

# Ajouter le répertoire courant au path
if getattr(sys, 'frozen', False):
    # Si l'app est compilée avec PyInstaller
    application_path = sys._MEIPASS
else:
    # Si l'app est exécutée normalement
    application_path = os.path.dirname(os.path.abspath(__file__))

os.chdir(application_path)

def open_browser():
    """Ouvre le navigateur après un court délai"""
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:5000')

if __name__ == '__main__':
    print("=" * 60)
    print("🎓 APPLICATION DE GESTION DES NOTES SCOLAIRES")
    print("=" * 60)
    print("\n📚 Démarrage de l'application...")
    print("🌐 Ouverture du navigateur dans quelques secondes...")
    print("\n⚠️  Pour arrêter l'application : Appuyez sur Ctrl+C")
    print("=" * 60)
    print()

    # Lancer l'ouverture du navigateur dans un thread séparé
    threading.Thread(target=open_browser, daemon=True).start()

    # Importer et lancer l'application Flask
    from app import app
    app.run(debug=False, host='127.0.0.1', port=5000, use_reloader=False)
