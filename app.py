from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from models import Database
from datetime import datetime
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.units import cm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import base64

app = Flask(__name__)
app.secret_key = 'votre_cle_secrete_ici'
db = Database()

@app.route('/')
def index():
    """Page d'accueil"""
    students = db.get_all_students()
    classes = db.get_all_classes()
    subjects = db.get_all_subjects()
    recent_grades = db.get_all_grades()[:10]  # 10 dernières notes

    return render_template('index.html',
                         students=students,
                         classes=classes,
                         subjects=subjects,
                         recent_grades=recent_grades)

# Routes pour les élèves
@app.route('/students')
def list_students():
    class_filter = request.args.get('class')
    students = db.get_all_students(class_filter)
    classes = db.get_all_classes()
    return render_template('students.html', students=students, classes=classes, selected_class=class_filter)

@app.route('/student/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        class_name = request.form['class_name']

        db.add_student(first_name, last_name, class_name)
        flash(f'Élève {first_name} {last_name} ajouté avec succès!', 'success')
        return redirect(url_for('list_students'))

    return render_template('add_student.html')

@app.route('/student/<int:student_id>')
def view_student(student_id):
    student = db.get_student(student_id)
    if not student:
        flash('Élève non trouvé!', 'error')
        return redirect(url_for('list_students'))

    grades = db.get_student_grades(student_id)
    comments = db.get_student_comments(student_id)
    stats = db.get_student_stats(student_id)

    return render_template('view_student.html',
                         student=student,
                         grades=grades,
                         comments=comments,
                         stats=stats)

# Routes pour les matières
@app.route('/subjects')
def list_subjects():
    subjects = db.get_all_subjects()
    return render_template('subjects.html', subjects=subjects)

@app.route('/subject/add', methods=['GET', 'POST'])
def add_subject():
    if request.method == 'POST':
        name = request.form['name']
        coefficient = float(request.form.get('coefficient', 1.0))

        result = db.add_subject(name, coefficient)
        if result:
            flash(f'Matière {name} ajoutée avec succès!', 'success')
        else:
            flash(f'La matière {name} existe déjà!', 'error')
        return redirect(url_for('list_subjects'))

    return render_template('add_subject.html')

# Routes pour les notes
@app.route('/grade/add', methods=['GET', 'POST'])
def add_grade():
    if request.method == 'POST':
        student_id = int(request.form['student_id'])
        subject_id = int(request.form['subject_id'])
        grade = float(request.form['grade'])
        max_grade = float(request.form.get('max_grade', 20.0))
        grade_type = request.form.get('grade_type', 'Devoir')
        date = request.form.get('date', datetime.now().strftime('%Y-%m-%d'))
        comment = request.form.get('comment', '')

        db.add_grade(student_id, subject_id, grade, max_grade, grade_type, date, comment)
        flash('Note ajoutée avec succès!', 'success')
        return redirect(url_for('view_student', student_id=student_id))

    students = db.get_all_students()
    subjects = db.get_all_subjects()
    student_id = request.args.get('student_id')

    return render_template('add_grade.html',
                         students=students,
                         subjects=subjects,
                         selected_student=student_id)

# Routes pour les commentaires
@app.route('/comment/add', methods=['GET', 'POST'])
def add_comment():
    if request.method == 'POST':
        student_id = int(request.form['student_id'])
        comment = request.form['comment']
        category = request.form.get('category', 'Général')
        date = request.form.get('date', datetime.now().strftime('%Y-%m-%d'))

        db.add_comment(student_id, comment, category, date)
        flash('Commentaire ajouté avec succès!', 'success')
        return redirect(url_for('view_student', student_id=student_id))

    students = db.get_all_students()
    student_id = request.args.get('student_id')

    return render_template('add_comment.html',
                         students=students,
                         selected_student=student_id)

# Routes pour les rapports
@app.route('/reports')
def reports():
    classes = db.get_all_classes()
    students = db.get_all_students()
    return render_template('reports.html', classes=classes, students=students)

@app.route('/report/student/<int:student_id>')
def student_report(student_id):
    student = db.get_student(student_id)
    if not student:
        flash('Élève non trouvé!', 'error')
        return redirect(url_for('reports'))

    grades = db.get_student_grades(student_id)
    comments = db.get_student_comments(student_id)
    stats = db.get_student_stats(student_id)

    # Créer un graphique de l'évolution des notes
    chart_data = None
    if grades:
        import pandas as pd
        df = pd.DataFrame([dict(g) for g in grades])
        df['date'] = pd.to_datetime(df['date'])
        df['normalized_grade'] = (df['grade'] / df['max_grade']) * 20
        df = df.sort_values('date')

        plt.figure(figsize=(10, 6))
        for subject in df['subject_name'].unique():
            subject_data = df[df['subject_name'] == subject]
            plt.plot(subject_data['date'], subject_data['normalized_grade'], marker='o', label=subject)

        plt.xlabel('Date')
        plt.ylabel('Note (/20)')
        plt.title(f'Évolution des notes - {student["first_name"]} {student["last_name"]}')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()

        # Convertir en base64 pour affichage HTML
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100)
        buffer.seek(0)
        chart_data = base64.b64encode(buffer.getvalue()).decode()
        plt.close()

    return render_template('student_report.html',
                         student=student,
                         grades=grades,
                         comments=comments,
                         stats=stats,
                         chart_data=chart_data)

@app.route('/report/class/<class_name>')
def class_report(class_name):
    students = db.get_all_students(class_name)
    class_stats = db.get_class_stats(class_name)

    # Créer un graphique des moyennes de la classe
    chart_data = None
    if class_stats:
        names = [s['name'] for s in class_stats]
        avgs = [s['avg'] for s in class_stats]

        plt.figure(figsize=(12, 6))
        bars = plt.bar(names, avgs, color='steelblue')

        # Colorer les barres selon la performance
        for i, bar in enumerate(bars):
            if avgs[i] >= 14:
                bar.set_color('green')
            elif avgs[i] >= 10:
                bar.set_color('orange')
            else:
                bar.set_color('red')

        plt.xlabel('Élèves')
        plt.ylabel('Moyenne (/20)')
        plt.title(f'Moyennes de la classe {class_name}')
        plt.xticks(rotation=45, ha='right')
        plt.axhline(y=10, color='r', linestyle='--', alpha=0.5, label='Moyenne requise (10)')
        plt.legend()
        plt.tight_layout()

        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100)
        buffer.seek(0)
        chart_data = base64.b64encode(buffer.getvalue()).decode()
        plt.close()

    return render_template('class_report.html',
                         class_name=class_name,
                         students=students,
                         class_stats=class_stats,
                         chart_data=chart_data)

@app.route('/report/student/<int:student_id>/pdf')
def generate_student_pdf(student_id):
    student = db.get_student(student_id)
    if not student:
        flash('Élève non trouvé!', 'error')
        return redirect(url_for('reports'))

    grades = db.get_student_grades(student_id)
    comments = db.get_student_comments(student_id)
    stats = db.get_student_stats(student_id)

    # Créer le PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # Titre
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=1  # Centre
    )

    title = Paragraph(f"Rapport scolaire - {student['first_name']} {student['last_name']}", title_style)
    elements.append(title)

    # Informations de l'élève
    info_data = [
        ['Classe:', student['class_name']],
        ['Moyenne générale:', f"{stats['overall_avg']}/20"],
        ['Nombre de notes:', str(stats['total_grades'])],
        ['Tendance:', f"{'+' if stats['trend'] > 0 else ''}{stats['trend']}"]
    ]

    info_table = Table(info_data, colWidths=[5*cm, 10*cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 20))

    # Notes
    if grades:
        elements.append(Paragraph("Notes détaillées", styles['Heading2']))
        elements.append(Spacer(1, 10))

        grade_data = [['Date', 'Matière', 'Type', 'Note', 'Commentaire']]
        for grade in grades:
            normalized = f"{(grade['grade'] / grade['max_grade']) * 20:.2f}/20"
            grade_data.append([
                grade['date'],
                grade['subject_name'],
                grade['grade_type'],
                normalized,
                grade['comment'][:30] if grade['comment'] else ''
            ])

        grade_table = Table(grade_data, colWidths=[2.5*cm, 4*cm, 3*cm, 2.5*cm, 5*cm])
        grade_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        elements.append(grade_table)
        elements.append(Spacer(1, 20))

    # Commentaires
    if comments:
        elements.append(Paragraph("Commentaires", styles['Heading2']))
        elements.append(Spacer(1, 10))

        for comment in comments:
            comment_text = f"<b>[{comment['date']} - {comment['category']}]</b><br/>{comment['comment']}"
            elements.append(Paragraph(comment_text, styles['Normal']))
            elements.append(Spacer(1, 10))

    # Générer le PDF
    doc.build(elements)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"rapport_{student['last_name']}_{student['first_name']}.pdf",
        mimetype='application/pdf'
    )

# Routes pour les barèmes
@app.route('/grading-scales')
def list_grading_scales():
    scales = db.get_all_grading_scales()
    active_scale = db.get_active_grading_scale()
    return render_template('grading_scales.html', scales=scales, active_scale=active_scale)

@app.route('/grading-scale/add', methods=['GET', 'POST'])
def add_grading_scale():
    if request.method == 'POST':
        name = request.form['name']
        excellent_min = float(request.form['excellent_min'])
        good_min = float(request.form['good_min'])
        average_min = float(request.form['average_min'])
        passing_min = float(request.form['passing_min'])
        poor_min = float(request.form['poor_min'])

        result = db.add_grading_scale(name, excellent_min, good_min, average_min, passing_min, poor_min)
        if result:
            flash(f'Barème "{name}" ajouté avec succès!', 'success')
        else:
            flash(f'Un barème avec ce nom existe déjà!', 'error')
        return redirect(url_for('list_grading_scales'))

    return render_template('add_grading_scale.html')

@app.route('/grading-scale/activate/<int:scale_id>')
def activate_grading_scale(scale_id):
    db.set_active_grading_scale(scale_id)
    flash('Barème activé avec succès!', 'success')
    return redirect(url_for('list_grading_scales'))

# Routes pour les évaluations de comportement
@app.route('/behavior/add', methods=['GET', 'POST'])
def add_behavior_assessment():
    if request.method == 'POST':
        student_id = int(request.form['student_id'])
        participation_level = int(request.form['participation_level'])
        behavior_level = int(request.form['behavior_level'])
        work_quality = int(request.form['work_quality'])
        punctuality = int(request.form['punctuality'])
        comment = request.form.get('comment', '')
        date = request.form.get('date', datetime.now().strftime('%Y-%m-%d'))

        assessment_id, auto_grade = db.add_behavior_assessment(
            student_id, participation_level, behavior_level,
            work_quality, punctuality, comment, date
        )

        flash(f'Évaluation enregistrée avec succès! Note générée automatiquement : {auto_grade}/20', 'success')
        return redirect(url_for('view_student', student_id=student_id))

    students = db.get_all_students()
    student_id = request.args.get('student_id')

    return render_template('add_behavior_assessment.html',
                         students=students,
                         selected_student=student_id)

@app.route('/student/<int:student_id>/behavior')
def view_student_behavior(student_id):
    student = db.get_student(student_id)
    if not student:
        flash('Élève non trouvé!', 'error')
        return redirect(url_for('list_students'))

    assessments = db.get_student_behavior_assessments(student_id)
    behavior_stats = db.get_behavior_stats(student_id)

    return render_template('student_behavior.html',
                         student=student,
                         assessments=assessments,
                         stats=behavior_stats)

# Route pour télécharger une sauvegarde de la base de données
@app.route('/backup/download')
def download_backup():
    """Télécharge une copie de la base de données"""
    import shutil

    # Créer une copie temporaire
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_name = f'backup_{timestamp}.db'
    temp_path = f'/tmp/{backup_name}'

    shutil.copy2(db.db_name, temp_path)

    flash('Sauvegarde téléchargée avec succès !', 'success')

    return send_file(
        temp_path,
        as_attachment=True,
        download_name=backup_name,
        mimetype='application/x-sqlite3'
    )

if __name__ == '__main__':
    print("=" * 50)
    print("Application de gestion des notes scolaires")
    print("=" * 50)
    print("\nL'application démarre sur http://127.0.0.1:5000")
    print("Appuyez sur Ctrl+C pour arrêter le serveur\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
