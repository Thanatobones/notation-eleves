@echo off
REM Script de lancement rapide pour Windows

echo ======================================================
echo APPLICATION DE GESTION DES NOTES
echo ======================================================
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo Python n'est pas installe
    echo Installez Python depuis https://python.org
    pause
    exit /b 1
)

REM Vérifier si les dépendances sont installées
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo Installation des dependances...
    pip install -r requirements.txt
)

REM Lancer l'application
echo Demarrage de l'application...
python run.py

pause
