#!/usr/bin/env python3
"""
Script pour créer un exécutable standalone de l'application
Usage: python build_executable.py
"""

import os
import sys
import subprocess
import shutil

def check_pyinstaller():
    """Vérifie si PyInstaller est installé"""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False

def install_pyinstaller():
    """Installe PyInstaller"""
    print("📦 Installation de PyInstaller...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

def build_executable():
    """Compile l'application en exécutable"""
    print("\n🔨 Compilation de l'application...")

    # Paramètres PyInstaller
    cmd = [
        "pyinstaller",
        "--onefile",  # Un seul fichier exécutable
        "--windowed",  # Pas de console (commentez cette ligne si vous voulez voir les logs)
        "--name=GestionNotes",
        "--icon=NONE",  # Pas d'icône personnalisée
        "--add-data=templates:templates",  # Inclure le dossier templates
        "--add-data=static:static",  # Inclure le dossier static
        "--hidden-import=pandas",
        "--hidden-import=matplotlib",
        "--hidden-import=reportlab",
        "--hidden-import=flask",
        "run.py"
    ]

    # Ajuster la syntaxe pour Windows
    if sys.platform == "win32":
        cmd[6] = "--add-data=templates;templates"
        cmd[7] = "--add-data=static;static"

    subprocess.check_call(cmd)

def clean_build_files():
    """Nettoie les fichiers de build temporaires"""
    print("\n🧹 Nettoyage des fichiers temporaires...")

    dirs_to_remove = ['build', '__pycache__']
    files_to_remove = ['GestionNotes.spec']

    for dir_name in dirs_to_remove:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"   ✓ Supprimé: {dir_name}/")

    for file_name in files_to_remove:
        if os.path.exists(file_name):
            os.remove(file_name)
            print(f"   ✓ Supprimé: {file_name}")

def main():
    print("=" * 60)
    print("🎓 BUILD - APPLICATION DE GESTION DES NOTES")
    print("=" * 60)

    # Vérifier PyInstaller
    if not check_pyinstaller():
        print("\n⚠️  PyInstaller n'est pas installé")
        response = input("Voulez-vous l'installer maintenant ? (o/n) : ")
        if response.lower() in ['o', 'oui', 'y', 'yes']:
            install_pyinstaller()
        else:
            print("❌ PyInstaller est requis pour créer l'exécutable")
            sys.exit(1)

    # Compiler
    try:
        build_executable()
        print("\n✅ Compilation réussie !")

        # Nettoyer
        clean_build_files()

        print("\n" + "=" * 60)
        print("🎉 EXÉCUTABLE CRÉÉ AVEC SUCCÈS !")
        print("=" * 60)
        print("\n📁 Vous trouverez l'exécutable dans le dossier : dist/")

        if sys.platform == "win32":
            print("   📄 Fichier: dist/GestionNotes.exe")
        elif sys.platform == "darwin":
            print("   📄 Fichier: dist/GestionNotes")
        else:
            print("   📄 Fichier: dist/GestionNotes")

        print("\n💡 Double-cliquez sur l'exécutable pour lancer l'application !")
        print("   L'application ouvrira automatiquement votre navigateur.")
        print("\n⚠️  Note: La première exécution peut prendre quelques secondes.")

    except Exception as e:
        print(f"\n❌ Erreur lors de la compilation: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
