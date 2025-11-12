from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector

# Initialize Flask app
app = Flask(__name__)
import os
app.secret_key = os.getenv('SECRET_KEY', 'temporarysecret')

# MySQL Database connection
mydb = mysql.connector.connect(
    host="localhost",
    user="root",           
    database="bug_Tracker" 
)

# ------------------ LOGIN ------------------
@app.route('/', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

       
        if username == "admin" and password == "admin":
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        else:
            error = "Invalid credentials. Please try again."

    return render_template('login.html', error=error)

# ------------------ DASHBOARD ------------------
@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('dashboard.html')

# ------------------ LOGOUT ------------------
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

# ------------------ BUG LIST ------------------
@app.route('/bugs')
def bugs_list():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    cur = mydb.cursor()
    cur.execute("SELECT * FROM bugs ORDER BY created_date DESC")
    bugs = cur.fetchall()
    return render_template('bug_list.html', bugs=bugs)


# ------------------ ADD NEW BUG ------------------
@app.route('/bugs/new', methods=['GET', 'POST'])
def add_bug():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        status = request.form['status']
        priority = request.form['priority']

        cur = mydb.cursor()
        cur.execute(
            "INSERT INTO bugs (title, description, status, priority) VALUES (%s, %s, %s, %s)",
            (title, description, status, priority)
        )
        mydb.commit()
        return redirect(url_for('bugs_list'))

    return render_template('bug_new.html')

# ------------------ VIEW BUG ------------------
@app.route('/bugs/view/<int:bug_id>')
def view_bug(bug_id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    cur = mydb.cursor()
    cur.execute("SELECT * FROM bugs WHERE id=%s", (bug_id,))
    bug = cur.fetchone()
    return render_template('bug_view.html', bug=bug)

# ------------------ EDIT BUG ------------------
@app.route('/bugs/edit/<int:bug_id>', methods=['GET', 'POST'])
def edit_bug(bug_id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    cur = mydb.cursor()

    if request.method == 'GET':
        cur.execute("SELECT * FROM bugs WHERE id=%s", (bug_id,))
        bug = cur.fetchone()
        return render_template('bug_edit.html', bug=bug)

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        status = request.form['status']
        priority = request.form['priority']

        cur.execute(
            "UPDATE bugs SET title=%s, description=%s, status=%s, priority=%s WHERE id=%s",
            (title, description, status, priority, bug_id)
        )
        mydb.commit()
        return redirect(url_for('bugs_list'))

# ------------------ DELETE BUG ------------------
@app.route('/bugs/delete/<int:bug_id>')
def delete_bug(bug_id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    cur = mydb.cursor()
    cur.execute("DELETE FROM bugs WHERE id=%s", (bug_id,))
    mydb.commit()

    return redirect(url_for('bugs_list'))


# Run Flask app
if __name__ == '__main__':
    app.run(debug=True)