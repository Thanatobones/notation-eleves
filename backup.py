#!/usr/bin/env python3
"""
Utilitaire de sauvegarde et restauration des données
"""

import os
import shutil
import sqlite3
import json
from datetime import datetime

DB_FILE = 'school_grades.db'
BACKUP_DIR = 'backups'

def create_backup_dir():
    """Crée le dossier de sauvegarde s'il n'existe pas"""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
        print(f"✓ Dossier '{BACKUP_DIR}/' créé")

def backup_database():
    """Sauvegarde la base de données avec horodatage"""
    if not os.path.exists(DB_FILE):
        print(f"❌ Base de données '{DB_FILE}' introuvable")
        return False

    create_backup_dir()

    # Nom du fichier de sauvegarde avec date et heure
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = os.path.join(BACKUP_DIR, f'backup_{timestamp}.db')

    # Copier la base de données
    shutil.copy2(DB_FILE, backup_file)

    # Obtenir la taille
    size = os.path.getsize(backup_file) / 1024  # En Ko

    print(f"\n✅ Sauvegarde créée avec succès !")
    print(f"   📁 Fichier: {backup_file}")
    print(f"   📊 Taille: {size:.2f} Ko")
    print(f"   📅 Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

    return True

def export_to_json():
    """Exporte toutes les données en JSON"""
    if not os.path.exists(DB_FILE):
        print(f"❌ Base de données '{DB_FILE}' introuvable")
        return False

    create_backup_dir()

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    json_file = os.path.join(BACKUP_DIR, f'export_{timestamp}.json')

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row

    data = {
        'export_date': datetime.now().isoformat(),
        'students': [],
        'subjects': [],
        'grades': [],
        'comments': [],
        'grading_scales': [],
        'behavior_assessments': []
    }

    # Exporter chaque table
    tables = {
        'students': 'students',
        'subjects': 'subjects',
        'grades': 'grades',
        'student_comments': 'comments',
        'grading_scales': 'grading_scales',
        'behavior_assessments': 'behavior_assessments'
    }

    for table, key in tables.items():
        cursor = conn.execute(f'SELECT * FROM {table}')
        data[key] = [dict(row) for row in cursor.fetchall()]

    conn.close()

    # Écrire le fichier JSON
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    size = os.path.getsize(json_file) / 1024

    print(f"\n✅ Export JSON créé avec succès !")
    print(f"   📁 Fichier: {json_file}")
    print(f"   📊 Taille: {size:.2f} Ko")
    print(f"   📊 Données exportées:")
    print(f"      - {len(data['students'])} élèves")
    print(f"      - {len(data['subjects'])} matières")
    print(f"      - {len(data['grades'])} notes")
    print(f"      - {len(data['comments'])} commentaires")
    print(f"      - {len(data['behavior_assessments'])} évaluations comportementales")

    return True

def list_backups():
    """Liste toutes les sauvegardes disponibles"""
    if not os.path.exists(BACKUP_DIR):
        print("❌ Aucune sauvegarde trouvée")
        return []

    backups = []
    for file in os.listdir(BACKUP_DIR):
        if file.startswith('backup_') and file.endswith('.db'):
            filepath = os.path.join(BACKUP_DIR, file)
            size = os.path.getsize(filepath) / 1024
            mtime = os.path.getmtime(filepath)
            date = datetime.fromtimestamp(mtime)

            backups.append({
                'file': file,
                'path': filepath,
                'size': size,
                'date': date
            })

    backups.sort(key=lambda x: x['date'], reverse=True)

    if backups:
        print(f"\n📦 Sauvegardes disponibles ({len(backups)}):\n")
        for i, backup in enumerate(backups, 1):
            print(f"   {i}. {backup['file']}")
            print(f"      📅 {backup['date'].strftime('%d/%m/%Y %H:%M:%S')}")
            print(f"      📊 {backup['size']:.2f} Ko\n")
    else:
        print("❌ Aucune sauvegarde trouvée")

    return backups

def restore_backup(backup_file):
    """Restaure une sauvegarde"""
    if not os.path.exists(backup_file):
        print(f"❌ Fichier de sauvegarde introuvable: {backup_file}")
        return False

    # Sauvegarder la base actuelle avant de restaurer
    if os.path.exists(DB_FILE):
        print("⚠️  Sauvegarde de la base actuelle avant restauration...")
        current_backup = DB_FILE + '.before_restore'
        shutil.copy2(DB_FILE, current_backup)
        print(f"   ✓ Base actuelle sauvegardée: {current_backup}")

    # Restaurer
    shutil.copy2(backup_file, DB_FILE)

    print(f"\n✅ Base de données restaurée depuis: {backup_file}")
    return True

def main():
    print("=" * 60)
    print("💾 GESTION DES SAUVEGARDES")
    print("=" * 60)
    print("\n1. Créer une sauvegarde (.db)")
    print("2. Exporter en JSON")
    print("3. Lister les sauvegardes")
    print("4. Restaurer une sauvegarde")
    print("5. Quitter")

    choice = input("\nVotre choix (1-5) : ").strip()

    if choice == '1':
        backup_database()
    elif choice == '2':
        export_to_json()
    elif choice == '3':
        list_backups()
    elif choice == '4':
        backups = list_backups()
        if backups:
            try:
                num = int(input("\nNuméro de la sauvegarde à restaurer : "))
                if 1 <= num <= len(backups):
                    confirm = input("⚠️  Êtes-vous sûr ? (o/n) : ")
                    if confirm.lower() in ['o', 'oui']:
                        restore_backup(backups[num-1]['path'])
                else:
                    print("❌ Numéro invalide")
            except ValueError:
                print("❌ Entrée invalide")
    elif choice == '5':
        print("👋 Au revoir !")
        return
    else:
        print("❌ Choix invalide")

if __name__ == '__main__':
    main()
