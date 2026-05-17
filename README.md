# 📚 Application de Gestion des Notes Scolaires

Application web complète pour gérer les notes, le comportement et les performances des élèves de lycée.

## ✨ Fonctionnalités

### Gestion des élèves
- ➕ Ajout et gestion des élèves par classe
- 📊 Suivi individuel des performances
- 📈 Visualisation de l'évolution des résultats

### Gestion des notes
- 📝 Saisie rapide des notes (devoirs, contrôles, examens, oraux, TP)
- 🎯 Notes sur barèmes personnalisables (ex: /10, /20, /100)
- 📉 Calcul automatique des moyennes par matière
- 📊 Statistiques détaillées et tendances

### Évaluation comportement & participation
**🆕 Système de notation automatique !**
- Évaluation sur 4 critères :
  - **Participation** (30%) : Niveau d'engagement en classe
  - **Comportement** (25%) : Attitude et respect
  - **Qualité du travail** (30%) : Soin et efforts
  - **Ponctualité** (15%) : Respect des horaires
- 🤖 **Génération automatique de notes** sur 20 basée sur ces critères
- 💬 **Commentaires automatiques** générés selon les évaluations
- 📊 Statistiques comportementales par élève

### Barèmes paramétrables
- 📏 Création de barèmes personnalisés (ex: barème standard, barème IB, barème exigeant)
- ⚙️ Définition des seuils : Excellent, Bien, Assez bien, Passable, Insuffisant
- 🔄 Changement de barème actif à tout moment
- 🏷️ Appréciations automatiques selon le barème choisi

### Rapports et statistiques
- 📄 Rapports détaillés par élève (avec graphiques d'évolution)
- 📊 Rapports par classe avec classement
- 📥 Export PDF des bulletins
- 📈 Graphiques et visualisations interactives

## 🚀 Installation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner ou télécharger le projet**
```bash
cd braian
```

2. **Créer un environnement virtuel (recommandé)**
```bash
python3 -m venv venv
source venv/bin/activate  # Sur Linux/Mac
# ou
venv\Scripts\activate  # Sur Windows
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Lancer l'application**
```bash
python app.py
```

5. **Accéder à l'application**
Ouvrez votre navigateur et allez à : `http://127.0.0.1:5000`

## 📖 Guide d'utilisation

### Première utilisation

1. **Ajouter des matières**
   - Allez dans "Matières" → "Ajouter une matière"
   - Définissez le nom et le coefficient

2. **Configurer un barème (optionnel)**
   - Allez dans "Barèmes" → "Ajouter un barème"
   - Définissez les seuils selon vos besoins
   - Un barème standard français est créé par défaut

3. **Ajouter des élèves**
   - Allez dans "Élèves" → "Ajouter un élève"
   - Renseignez nom, prénom et classe

4. **Saisir des notes**
   - Cliquez sur "Ajouter une note"
   - Sélectionnez l'élève, la matière, et saisissez la note
   - Le système convertit automatiquement sur 20

### Évaluation du comportement

1. **Créer une évaluation**
   - Cliquez sur "Évaluer comportement"
   - Sélectionnez l'élève et la date
   - Évaluez chaque critère de 1 (très insuffisant) à 5 (excellent)
   - **Le système génère automatiquement** :
     - Une note sur 20 basée sur les critères pondérés
     - Un commentaire détaillé et personnalisé

2. **Consulter les évaluations**
   - Allez sur le profil de l'élève
   - Cliquez sur "Voir évaluations comportement"
   - Consultez l'historique et les moyennes

### Génération de rapports

1. **Rapport individuel**
   - Allez dans "Rapports"
   - Sélectionnez un élève
   - Visualisez les graphiques et statistiques
   - Téléchargez le PDF si nécessaire

2. **Rapport de classe**
   - Allez dans "Rapports"
   - Sélectionnez une classe
   - Consultez le classement et les moyennes

## 🎯 Système de notation automatique

### Calcul de la note comportementale

La note est calculée selon la formule :
```
Note = (Participation × 0.30) + (Comportement × 0.25) + (Qualité travail × 0.30) + (Ponctualité × 0.15)
```

Conversion des niveaux en notes :
- Niveau 5 (Excellent) = 20/20
- Niveau 4 (Bien) = 16/20
- Niveau 3 (Passable) = 12/20
- Niveau 2 (Insuffisant) = 8/20
- Niveau 1 (Très insuffisant) = 4/20

### Génération automatique de commentaires

Le système génère des commentaires personnalisés basés sur :
- Le niveau de chaque critère
- L'appréciation globale selon le barème actif
- Des phrases contextuelles adaptées

Exemple de commentaire généré :
> "Participation correcte. Comportement acceptable. Travail satisfaisant. Appréciation globale : Passable."

## 🔧 Structure du projet

```
braian/
├── app.py                  # Application Flask principale
├── models.py               # Modèles de base de données
├── requirements.txt        # Dépendances Python
├── school_grades.db       # Base de données SQLite (créée automatiquement)
├── templates/             # Templates HTML
│   ├── base.html
│   ├── index.html
│   ├── students.html
│   ├── add_behavior_assessment.html
│   ├── grading_scales.html
│   └── ...
└── static/
    └── css/
        └── style.css      # Styles CSS
```

## 💡 Astuces

- **Barèmes multiples** : Créez différents barèmes pour différentes situations (standard, exigeant, IB, etc.)
- **Évaluations régulières** : Évaluez le comportement une fois par semaine pour un suivi optimal
- **Commentaires personnalisés** : Le système génère des commentaires mais vous pouvez les personnaliser
- **Export PDF** : Utilisez les PDF pour les réunions parents-professeurs
- **Graphiques** : Les graphiques montrent l'évolution, parfait pour identifier les tendances

## 📊 Base de données

L'application utilise SQLite, une base de données légère et intégrée.
- Pas besoin de serveur de base de données
- Fichier `school_grades.db` créé automatiquement au premier lancement
- Sauvegarde facile : copiez simplement le fichier .db

## 🛡️ Sécurité et confidentialité

- Toutes les données sont stockées localement
- Aucune connexion internet requise
- Aucune transmission de données personnelles
- Idéal pour le RGPD

## 🆘 Dépannage

### L'application ne démarre pas
```bash
# Vérifiez que toutes les dépendances sont installées
pip install -r requirements.txt

# Vérifiez la version de Python
python --version  # Doit être 3.8 ou supérieur
```

### Erreur de base de données
```bash
# Supprimez le fichier de base de données et relancez
rm school_grades.db
python app.py
```

### Port déjà utilisé
```bash
# L'application démarre sur le port 5000
# Si occupé, modifiez dans app.py la ligne :
# app.run(debug=True, host='0.0.0.0', port=5001)
```

## 📝 TODO / Améliorations futures

- [ ] Import/Export CSV des notes
- [ ] Envoi de rapports par email
- [ ] Authentification multi-utilisateurs
- [ ] Application mobile
- [ ] Graphiques plus avancés
- [ ] Comparaison inter-classes

## 📄 Licence

Ce projet est open source et gratuit pour un usage éducatif.

## 👨‍🏫 Support

Pour toute question ou suggestion, créez une issue sur le dépôt du projet.

---

**Bonne gestion de vos notes !** 📚✨
