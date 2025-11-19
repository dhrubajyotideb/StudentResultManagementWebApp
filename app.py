from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import os
from db import get_connection

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads/'

# Home page - Add Student
@app.route('/', methods=['GET', 'POST'])
def index():
    conn = get_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        dob = request.form['dob']
        roll = request.form['roll']
        photo = request.files['photo']

        # Save uploaded photo
        photo_filename = secure_filename(photo.filename)
        photo.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_filename))

        # ✅ FIX: Insert student & return the correct ID
        cursor.execute("""
            INSERT INTO Students (name, dob, roll_number, photo)
            OUTPUT INSERTED.id
            VALUES (?, ?, ?, ?)
        """, name, dob, roll, photo_filename)
        student_id = cursor.fetchone()[0]  # ✅ always returns correct ID
        conn.commit()

        # ✅ FIX: Insert subjects properly linked to student_id
        for i in range(1, 7):
            subj = request.form.get(f'subject{i}')
            marks = request.form.get(f'marks{i}')
            if subj and marks:
                cursor.execute("""
                    INSERT INTO Subjects (student_id, subject_name, marks)
                    VALUES (?, ?, ?)
                """, student_id, subj, int(marks))
        conn.commit()
        conn.close()

        return redirect(url_for('result'))

    conn.close()
    return render_template('index.html')


# View Result Page
@app.route('/result', methods=['GET', 'POST'])
def result():
    conn = get_connection()
    cursor = conn.cursor()
    students = []

    if request.method == 'POST':
        roll = request.form['roll']
        dob = request.form['dob']

        query = """
            SELECT s.name, s.roll_number, s.dob, s.photo,
                   sub.subject_name, sub.marks
            FROM Students s
            LEFT JOIN Subjects sub ON s.id = sub.student_id
            WHERE s.roll_number = ? AND s.dob = ?
            ORDER BY sub.subject_name
        """
        cursor.execute(query, roll, dob)
        rows = cursor.fetchall()

        if rows:
            student = {
                'name': rows[0][0],
                'roll_number': rows[0][1],
                'dob': rows[0][2],
                'photo': rows[0][3],
                'subjects': []
            }
            for row in rows:
                if row[4]:
                    student['subjects'].append({'name': row[4], 'marks': row[5]})
            students.append(student)

    conn.close()
    return render_template('result.html', students=students)


if __name__ == '__main__':
    app.run(debug=True)
