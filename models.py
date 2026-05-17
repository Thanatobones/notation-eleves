import sqlite3
from datetime import datetime
import pandas as pd

class Database:
    def __init__(self, db_name='school_grades.db'):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Initialise la base de données avec les tables nécessaires"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Table des élèves
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                class_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Table des matières
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                coefficient REAL DEFAULT 1.0
            )
        ''')

        # Table des notes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                grade REAL NOT NULL,
                max_grade REAL DEFAULT 20.0,
                grade_type TEXT DEFAULT 'Devoir',
                date DATE NOT NULL,
                comment TEXT,
                FOREIGN KEY (student_id) REFERENCES students (id) ON DELETE CASCADE,
                FOREIGN KEY (subject_id) REFERENCES subjects (id) ON DELETE CASCADE
            )
        ''')

        # Table des commentaires généraux
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS student_comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                comment TEXT NOT NULL,
                date DATE NOT NULL,
                category TEXT DEFAULT 'Général',
                FOREIGN KEY (student_id) REFERENCES students (id) ON DELETE CASCADE
            )
        ''')

        # Table des barèmes paramétrables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS grading_scales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                excellent_min REAL DEFAULT 16.0,
                good_min REAL DEFAULT 14.0,
                average_min REAL DEFAULT 12.0,
                passing_min REAL DEFAULT 10.0,
                poor_min REAL DEFAULT 8.0,
                is_active INTEGER DEFAULT 1
            )
        ''')

        # Ajouter un barème par défaut si la table est vide
        cursor.execute('SELECT COUNT(*) FROM grading_scales')
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO grading_scales
                (name, excellent_min, good_min, average_min, passing_min, poor_min, is_active)
                VALUES ('Barème standard français', 16.0, 14.0, 12.0, 10.0, 8.0, 1)
            ''')

        # Table pour les évaluations de comportement et participation
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS behavior_assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                date DATE NOT NULL,
                participation_level INTEGER DEFAULT 3,
                behavior_level INTEGER DEFAULT 3,
                work_quality INTEGER DEFAULT 3,
                punctuality INTEGER DEFAULT 3,
                comment TEXT,
                auto_generated_grade REAL,
                FOREIGN KEY (student_id) REFERENCES students (id) ON DELETE CASCADE,
                CHECK (participation_level BETWEEN 1 AND 5),
                CHECK (behavior_level BETWEEN 1 AND 5),
                CHECK (work_quality BETWEEN 1 AND 5),
                CHECK (punctuality BETWEEN 1 AND 5)
            )
        ''')

        conn.commit()
        conn.close()

    # Méthodes pour les élèves
    def add_student(self, first_name, last_name, class_name):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO students (first_name, last_name, class_name) VALUES (?, ?, ?)',
            (first_name, last_name, class_name)
        )
        conn.commit()
        student_id = cursor.lastrowid
        conn.close()
        return student_id

    def get_all_students(self, class_name=None):
        conn = self.get_connection()
        if class_name:
            students = conn.execute(
                'SELECT * FROM students WHERE class_name = ? ORDER BY last_name, first_name',
                (class_name,)
            ).fetchall()
        else:
            students = conn.execute(
                'SELECT * FROM students ORDER BY class_name, last_name, first_name'
            ).fetchall()
        conn.close()
        return students

    def get_student(self, student_id):
        conn = self.get_connection()
        student = conn.execute('SELECT * FROM students WHERE id = ?', (student_id,)).fetchone()
        conn.close()
        return student

    def get_all_classes(self):
        conn = self.get_connection()
        classes = conn.execute('SELECT DISTINCT class_name FROM students ORDER BY class_name').fetchall()
        conn.close()
        return [c['class_name'] for c in classes]

    # Méthodes pour les matières
    def add_subject(self, name, coefficient=1.0):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO subjects (name, coefficient) VALUES (?, ?)',
                (name, coefficient)
            )
            conn.commit()
            subject_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            subject_id = None
        conn.close()
        return subject_id

    def get_all_subjects(self):
        conn = self.get_connection()
        subjects = conn.execute('SELECT * FROM subjects ORDER BY name').fetchall()
        conn.close()
        return subjects

    def get_subject(self, subject_id):
        conn = self.get_connection()
        subject = conn.execute('SELECT * FROM subjects WHERE id = ?', (subject_id,)).fetchone()
        conn.close()
        return subject

    # Méthodes pour les notes
    def add_grade(self, student_id, subject_id, grade, max_grade=20.0, grade_type='Devoir', date=None, comment=''):
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO grades (student_id, subject_id, grade, max_grade, grade_type, date, comment) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (student_id, subject_id, grade, max_grade, grade_type, date, comment)
        )
        conn.commit()
        grade_id = cursor.lastrowid
        conn.close()
        return grade_id

    def get_student_grades(self, student_id):
        conn = self.get_connection()
        grades = conn.execute('''
            SELECT g.*, s.name as subject_name, s.coefficient
            FROM grades g
            JOIN subjects s ON g.subject_id = s.id
            WHERE g.student_id = ?
            ORDER BY g.date DESC
        ''', (student_id,)).fetchall()
        conn.close()
        return grades

    def get_all_grades(self):
        conn = self.get_connection()
        grades = conn.execute('''
            SELECT g.*, s.name as subject_name, st.first_name, st.last_name, st.class_name
            FROM grades g
            JOIN subjects s ON g.subject_id = s.id
            JOIN students st ON g.student_id = st.id
            ORDER BY g.date DESC
        ''').fetchall()
        conn.close()
        return grades

    # Méthodes pour les commentaires
    def add_comment(self, student_id, comment, category='Général', date=None):
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO student_comments (student_id, comment, date, category) VALUES (?, ?, ?, ?)',
            (student_id, comment, date, category)
        )
        conn.commit()
        comment_id = cursor.lastrowid
        conn.close()
        return comment_id

    def get_student_comments(self, student_id):
        conn = self.get_connection()
        comments = conn.execute(
            'SELECT * FROM student_comments WHERE student_id = ? ORDER BY date DESC',
            (student_id,)
        ).fetchall()
        conn.close()
        return comments

    # Méthodes pour les statistiques et rapports
    def get_student_stats(self, student_id):
        """Calcule les statistiques d'un élève"""
        conn = self.get_connection()

        # Moyenne générale
        stats = {}
        grades = self.get_student_grades(student_id)

        if grades:
            # Convertir en DataFrame pour faciliter les calculs
            df = pd.DataFrame([dict(g) for g in grades])

            # Normaliser les notes sur 20
            df['normalized_grade'] = (df['grade'] / df['max_grade']) * 20

            # Moyenne générale
            stats['overall_avg'] = round(df['normalized_grade'].mean(), 2)

            # Moyenne par matière
            subject_stats = df.groupby('subject_name').agg({
                'normalized_grade': ['mean', 'min', 'max', 'count']
            }).round(2)
            stats['by_subject'] = subject_stats.to_dict()

            # Tendance (amélioration ou baisse)
            df['date'] = pd.to_datetime(df['date'])
            df_sorted = df.sort_values('date')
            if len(df_sorted) >= 2:
                first_half = df_sorted.head(len(df_sorted)//2)['normalized_grade'].mean()
                second_half = df_sorted.tail(len(df_sorted)//2)['normalized_grade'].mean()
                stats['trend'] = round(second_half - first_half, 2)
            else:
                stats['trend'] = 0

            stats['total_grades'] = len(grades)
        else:
            stats['overall_avg'] = 0
            stats['by_subject'] = {}
            stats['trend'] = 0
            stats['total_grades'] = 0

        conn.close()
        return stats

    def get_class_stats(self, class_name):
        """Calcule les statistiques d'une classe"""
        students = self.get_all_students(class_name)
        class_stats = []

        for student in students:
            stats = self.get_student_stats(student['id'])
            class_stats.append({
                'student_id': student['id'],
                'name': f"{student['first_name']} {student['last_name']}",
                'avg': stats['overall_avg']
            })

        return class_stats

    # Méthodes pour les barèmes
    def add_grading_scale(self, name, excellent_min, good_min, average_min, passing_min, poor_min):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                '''INSERT INTO grading_scales
                (name, excellent_min, good_min, average_min, passing_min, poor_min, is_active)
                VALUES (?, ?, ?, ?, ?, ?, 1)''',
                (name, excellent_min, good_min, average_min, passing_min, poor_min)
            )
            conn.commit()
            scale_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            scale_id = None
        conn.close()
        return scale_id

    def get_all_grading_scales(self):
        conn = self.get_connection()
        scales = conn.execute('SELECT * FROM grading_scales ORDER BY name').fetchall()
        conn.close()
        return scales

    def get_active_grading_scale(self):
        conn = self.get_connection()
        scale = conn.execute('SELECT * FROM grading_scales WHERE is_active = 1 LIMIT 1').fetchone()
        conn.close()
        return scale

    def set_active_grading_scale(self, scale_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE grading_scales SET is_active = 0')
        cursor.execute('UPDATE grading_scales SET is_active = 1 WHERE id = ?', (scale_id,))
        conn.commit()
        conn.close()

    def get_grade_label(self, grade):
        """Retourne l'appréciation selon le barème actif"""
        scale = self.get_active_grading_scale()
        if not scale:
            return "Non évalué"

        if grade >= scale['excellent_min']:
            return "Excellent"
        elif grade >= scale['good_min']:
            return "Bien"
        elif grade >= scale['average_min']:
            return "Assez bien"
        elif grade >= scale['passing_min']:
            return "Passable"
        elif grade >= scale['poor_min']:
            return "Insuffisant"
        else:
            return "Très insuffisant"

    # Méthodes pour les évaluations de comportement
    def add_behavior_assessment(self, student_id, participation_level, behavior_level,
                                work_quality, punctuality, comment='', date=None):
        """
        Ajoute une évaluation de comportement et génère automatiquement une note
        Niveaux : 1 (Très insuffisant) à 5 (Excellent)
        """
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')

        # Calcul automatique de la note (moyenne pondérée des critères)
        weights = {
            'participation': 0.30,
            'behavior': 0.25,
            'work_quality': 0.30,
            'punctuality': 0.15
        }

        # Conversion des niveaux (1-5) en notes sur 20
        level_to_grade = {
            1: 4.0,   # Très insuffisant
            2: 8.0,   # Insuffisant
            3: 12.0,  # Passable
            4: 16.0,  # Bien
            5: 20.0   # Excellent
        }

        auto_grade = (
            level_to_grade[participation_level] * weights['participation'] +
            level_to_grade[behavior_level] * weights['behavior'] +
            level_to_grade[work_quality] * weights['work_quality'] +
            level_to_grade[punctuality] * weights['punctuality']
        )

        # Générer un commentaire automatique si vide
        if not comment:
            comment = self._generate_behavior_comment(
                participation_level, behavior_level, work_quality, punctuality, auto_grade
            )

        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            '''INSERT INTO behavior_assessments
            (student_id, date, participation_level, behavior_level, work_quality,
             punctuality, comment, auto_generated_grade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (student_id, date, participation_level, behavior_level, work_quality,
             punctuality, comment, round(auto_grade, 2))
        )
        conn.commit()
        assessment_id = cursor.lastrowid
        conn.close()

        return assessment_id, round(auto_grade, 2)

    def _generate_behavior_comment(self, participation, behavior, work_quality, punctuality, grade):
        """Génère automatiquement un commentaire basé sur les évaluations"""
        comments = []

        # Participation
        participation_comments = {
            1: "Participation très faible en classe",
            2: "Doit participer davantage",
            3: "Participation correcte",
            4: "Bonne participation",
            5: "Participation excellente et régulière"
        }
        comments.append(participation_comments[participation])

        # Comportement
        behavior_comments = {
            1: "Comportement problématique nécessitant une amélioration urgente",
            2: "Comportement à améliorer",
            3: "Comportement acceptable",
            4: "Bon comportement général",
            5: "Comportement exemplaire"
        }
        comments.append(behavior_comments[behavior])

        # Qualité du travail
        work_comments = {
            1: "Travail très insuffisant",
            2: "Travail incomplet ou de faible qualité",
            3: "Travail satisfaisant",
            4: "Travail de bonne qualité",
            5: "Travail excellent et soigné"
        }
        comments.append(work_comments[work_quality])

        # Ponctualité
        if punctuality <= 2:
            comments.append("Problèmes de ponctualité à résoudre")
        elif punctuality == 5:
            comments.append("Toujours ponctuel(le)")

        # Appréciation globale
        appreciation = self.get_grade_label(grade)
        comments.append(f"Appréciation globale : {appreciation}")

        return ". ".join(comments) + "."

    def get_student_behavior_assessments(self, student_id):
        conn = self.get_connection()
        assessments = conn.execute(
            '''SELECT * FROM behavior_assessments
            WHERE student_id = ?
            ORDER BY date DESC''',
            (student_id,)
        ).fetchall()
        conn.close()
        return assessments

    def get_behavior_stats(self, student_id):
        """Calcule les statistiques de comportement d'un élève"""
        assessments = self.get_student_behavior_assessments(student_id)

        if not assessments:
            return {
                'avg_grade': 0,
                'avg_participation': 0,
                'avg_behavior': 0,
                'avg_work_quality': 0,
                'avg_punctuality': 0,
                'total_assessments': 0
            }

        df = pd.DataFrame([dict(a) for a in assessments])

        return {
            'avg_grade': round(df['auto_generated_grade'].mean(), 2),
            'avg_participation': round(df['participation_level'].mean(), 2),
            'avg_behavior': round(df['behavior_level'].mean(), 2),
            'avg_work_quality': round(df['work_quality'].mean(), 2),
            'avg_punctuality': round(df['punctuality'].mean(), 2),
            'total_assessments': len(assessments)
        }
