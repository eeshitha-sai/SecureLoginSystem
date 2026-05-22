from flask import Flask, render_template, request, redirect, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import re

app = Flask(__name__)

# Secret Key for Session
app.secret_key = "secretkey123"

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# User Table
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# Create Database
with app.app_context():
    db.create_all()

# Home Route
@app.route('/')
def home():

    if 'user' in session:
        return render_template('dashboard.html', username=session['user'])

    return redirect('/login')

# Register Route
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # Username Validation
        if len(username) < 3:
            flash("Username must be at least 3 characters")
            return redirect('/register')

        # Password Validation
        if len(password) < 6:
            flash("Password must be at least 6 characters")
            return redirect('/register')

        if not re.search(r"[A-Z]", password):
            flash("Password must contain one uppercase letter")
            return redirect('/register')

        if not re.search(r"[0-9]", password):
            flash("Password must contain one number")
            return redirect('/register')

        # Check Existing User
        existing_user = User.query.filter_by(username=username).first()

        if existing_user:
            flash("Username already exists")
            return redirect('/register')

        # Hash Password
        hashed_password = generate_password_hash(password)

        # Save User
        new_user = User(
            username=username,
            password=hashed_password
        )

        db.session.add(new_user)
        db.session.commit()

        flash("Registration Successful")
        return redirect('/login')

    return render_template('register.html')

# Login Route
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):

            session['user'] = username

            flash("Login Successful")
            return redirect('/')

        else:
            flash("Invalid Username or Password")
            return redirect('/login')

    return render_template('login.html')
@app.route('/logout')
def logout():

    session.pop('user', None)

    flash("Logged Out Successfully")
    return redirect('/login')
if __name__ == '__main__':
    app.run(debug=True)