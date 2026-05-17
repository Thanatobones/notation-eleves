# 🚀 GUIDE DE LANCEMENT RAPIDE

## 🎯 3 façons de lancer l'application

### ⚡ OPTION 1 : Lancement rapide (recommandé)

**Sur Windows :**
- Double-cliquez sur `RUN_APP.bat`

**Sur Linux/Mac :**
```bash
./RUN_APP.sh
```

L'application s'ouvre automatiquement dans votre navigateur !

---

### 🔧 OPTION 2 : Lancement avec Python

```bash
# Installer les dépendances (une seule fois)
pip install -r requirements.txt

# Lancer l'application
python run.py
```

L'application ouvre automatiquement votre navigateur sur http://127.0.0.1:5000

---

### 📦 OPTION 3 : Créer un exécutable standalone (1 clic)

**Créer l'exécutable :**
```bash
python build_executable.py
```

**Ensuite :**
- Trouvez l'exécutable dans le dossier `dist/`
- Double-cliquez sur `GestionNotes` (ou `GestionNotes.exe` sur Windows)
- L'application démarre sans besoin de Python installé !

**Avantages de l'exécutable :**
- ✅ Aucune installation Python nécessaire
- ✅ Double-clic pour lancer
- ✅ Portable (copiez sur une clé USB)
- ✅ Ouvre automatiquement le navigateur

---

## ⚠️ Pour arrêter l'application

Appuyez sur `Ctrl+C` dans le terminal

---

## 🆘 Problèmes ?

**Python non installé ?**
- Téléchargez depuis https://python.org (version 3.8+)

**Port déjà utilisé ?**
- Modifiez le port dans `run.py` ligne 40 : `port=5001`

**L'exécutable ne se crée pas ?**
- Installez PyInstaller : `pip install pyinstaller`
- Relancez : `python build_executable.py`

---

## 🎓 C'est tout !

L'application la plus simple à lancer pour gérer vos notes ! 🎉
