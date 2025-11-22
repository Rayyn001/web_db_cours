import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")
app.config["MYSQL_HOST"] = "localhost"
app.config['MYSQL_PORT'] = 3306
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] =  ""
app.config["MYSQL_DB"] = "db_course"
mysql = MySQL(app)

@app.route('/')
def index():
    if 'is_logged_in' not in session:
        return redirect(url_for('login'))
    user_id = session.get('user_id')
    cur = mysql.connection.cursor()
    if request.args.get('order') == 'asc':
        cur.execute("SELECT * FROMCourses WHERE user_id=%s ORDER BY created_at ASC",
                    (user_id,))
    else:
        cur.execute("SELECT * FROMCourses WHERE user_id=%s ORDER BY created_at DESC",
                    (user_id,))
        Course = cur.fetchall()
        cur.close()
    return render_template('index.html',Course=Course)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        conf_password = request.form['conf_password']
        if password != conf_password:
            flash('Kata sandi tidak sama')
            return redirect(url_for('register'))
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        if user:
            flash('Email sudah digunakan')
            return render_template('register.html')
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO users(email, password) VALUES(%s, %s)",
                    (email, generate_password_hash(password)))
        mysql.connection.commit()
        cur.close()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        if user:
            if check_password_hash(user[2], password):
                session['is_logged_in'] = True
                session['user_id'] = user[0]
                print(f"DEBUG LOGIN: user_id set to {user[0]}")  
                return redirect(url_for('index'))
            flash("Kata sandi salah")
            return redirect(url_for('login'))
        flash("Email tidak terdaftar")
        return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/add', methods=['GET', 'POST'])
def add_course():
    if 'is_logged_in' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        user_id = session.get('user_id')
        print(f"DEBUG ADD_COURSE: user_id from session = {user_id}")  
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO course(title, author, user_id) VALUES(%s, %s, %s)", 
                    (title, author, user_id))
        mysql.connection.commit()
        cur.close()
        print(f"DEBUG ADD_COURSE:Course added with user_id = {user_id}")  
        return redirect(url_for('index'))
    return render_template('add_course.html')

@app.route('/delete/<int:course_id>')
def delete_course(course_id):
    if 'is_logged_in' not in session:
        return redirect(url_for('login'))
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM course WHERE id = %s AND user_id = %s", (course_id, session.get('user_id')))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('index'))


@app.route("/edit/<int:course_id>", methods=["GET", "POST"])
def edit_course(course_id):
    if 'is_logged_in' not in session:
        return redirect(url_for('login'))
    if request.method == "POST":
        new_title = request.form.get("title")
        new_author = request.form.get("author")
        cur = mysql.connection.cursor()
        cur.execute("UPDATE course SET title = %s, author = %s WHERE id = %s AND user_id = %s", 
                    (new_title, new_author, course_id, session.get('user_id')))
        mysql.connection.commit()
        cur.close()
        return redirect(url_for('index'))
    else:
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM course WHERE id = %s AND user_id = %s", (course_id, session.get('user_id')))
        course = cur.fetchone()
        cur.close()
        if course:
            return render_template("edit.html",
                                    title=course[1],
                                    author=course[2])

if __name__ == '__main__':
    app.run(debug=True)
