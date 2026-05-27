from flask import Flask, render_template, request, redirect, session, flash
from flask_mysqldb import MySQL
import jwt
import datetime

app = Flask(__name__)

# Secret Key
app.secret_key = 'supersecretkey'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'devops'
app.config['MYSQL_PASSWORD'] = 'Delvin@2006'
app.config['MYSQL_DB'] = 'studentdb'

# Initialize MySQL
mysql = MySQL(app)

# Home Route
@app.route('/')
def home():
    return redirect('/login')

# Register Route
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        try:

            cur = mysql.connection.cursor()

            cur.execute(
                "INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",
                (name, email, password)
            )

            mysql.connection.commit()

            cur.close()

            flash('Registration Successful')

            return redirect('/login')

        except Exception as e:
            return str(e)

    return render_template('register.html')

# Login Route
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        try:

            cur = mysql.connection.cursor()

            cur.execute(
                "SELECT * FROM users WHERE email=%s",
                (email,)
            )

            user = cur.fetchone()

            cur.close()

            if user:

                stored_password = user[3]

                # Password Check
                if stored_password == password:

                    session['user'] = user[1]

                    # JWT Token
                    token = jwt.encode(
                        {
                            'user': email,
                            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)
                        },
                        app.secret_key,
                        algorithm='HS256'
                    )

                    session['token'] = token

                    return redirect('/dashboard')

                else:
                    flash('Incorrect Password')

            else:
                flash('User Not Found')

        except Exception as e:
            return str(e)

    return render_template('login.html')

# Dashboard Route
@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect('/login')

    try:

        cur = mysql.connection.cursor()

        cur.execute("SELECT * FROM students")

        students = cur.fetchall()

        cur.close()

        return render_template(
            'dashboard.html',
            students=students
        )

    except Exception as e:
        return str(e)

# Add Student
@app.route('/add', methods=['POST'])
def add_student():

    if 'user' not in session:
        return redirect('/login')

    try:

        name = request.form['name']
        email = request.form['email']
        course = request.form['course']

        cur = mysql.connection.cursor()

        cur.execute(
            "INSERT INTO students(name,email,course) VALUES(%s,%s,%s)",
            (name, email, course)
        )

        mysql.connection.commit()

        cur.close()

        flash('Student Added Successfully')

        return redirect('/dashboard')

    except Exception as e:
        return str(e)

# Delete Student
@app.route('/delete/<string:id>')
def delete_student(id):

    if 'user' not in session:
        return redirect('/login')

    try:

        cur = mysql.connection.cursor()

        cur.execute(
            "DELETE FROM students WHERE id=%s",
            (id,)
        )

        mysql.connection.commit()

        cur.close()

        flash('Student Deleted Successfully')

        return redirect('/dashboard')

    except Exception as e:
        return str(e)

# Logout
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')

# Run Application
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)