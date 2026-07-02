from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from flask_sqlalchemy import SQLAlchemy

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from werkzeug.utils import secure_filename

import os
from dotenv import load_dotenv

# =========================================================
# FLASK APP CONFIGURATION
# =========================================================

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("SECRET_KEY")
# =========================================================
# PROFILE PHOTO CONFIG
# =========================================================

UPLOAD_FOLDER = 'static/uploads'

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# =========================================================
# MYSQL DATABASE CONNECTION
# =========================================================

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =========================================================
# DATABASE MODEL
# =========================================================

class User(db.Model):

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    fullname = db.Column(
        db.String(150),
        nullable=False
    )

    email = db.Column(
        db.String(150),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(300),
        nullable=False
    )

    role = db.Column(
        db.String(50)
    )

    program = db.Column(
        db.String(100)
    )

    start_year = db.Column(
        db.Integer
    )

    end_year = db.Column(
        db.Integer
    )

    profile_photo = db.Column(
        db.String(300)
    )

# =========================================================
# HOMEPAGE
# =========================================================

@app.route('/')
def home():

    return render_template(
        'homepage.html'
    )

# =========================================================
# LOGIN PAGE
# =========================================================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if 'user_id' in session:

        return redirect(
            url_for('dashboard')
        )

    if request.method == 'POST':

        email = request.form.get('email')

        password = request.form.get('password')

        user = User.query.filter_by(
            email=email
        ).first()

        if user and check_password_hash(
            user.password,
            password
        ):

            session['user_id'] = user.id

            session['user_name'] = user.fullname

            session['user_email'] = user.email

            flash("Login Successful!")

            return redirect(
                url_for('dashboard')
            )

        else:

            flash(
                "Invalid Email or Password"
            )

            return redirect(
                url_for('login')
            )

    return render_template(
        'login.html'
    )

# =========================================================
# REGISTER PAGE
# =========================================================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        fullname = request.form.get('fullname')

        email = request.form.get('email')

        password = request.form.get('password')

        role = request.form.get('role')

        program = request.form.get('program')

        start_year = request.form.get('start_year')

        end_year = request.form.get('end_year')

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:

            flash(
                "Email already registered!"
            )

            return redirect(
                url_for('register')
            )

        hashed_password = generate_password_hash(
            password
        )

        new_user = User(

            fullname=fullname,

            email=email,

            password=hashed_password,

            role=role,

            program=program,

            start_year=start_year,

            end_year=end_year
        )

        db.session.add(new_user)

        db.session.commit()

        flash(
            "Registration Successful! Please Login."
        )

        return redirect(
            url_for('login')
        )

    return render_template(
        'register.html'
    )

# =========================================================
# DASHBOARD
# =========================================================

@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:

        flash(
            "Please login first."
        )

        return redirect(
            url_for('login')
        )

    user = User.query.get(
        session['user_id']
    )

    return render_template(

        'dashboard.html',

        username=user.fullname,

        email=user.email,

        user=user
    )

# =========================================================
# PROFILE PHOTO UPLOAD
# =========================================================

@app.route('/upload_profile', methods=['POST'])
def upload_profile():

    if 'user_id' not in session:

        return redirect(
            url_for('login')
        )

    user = User.query.get(
        session['user_id']
    )

    photo = request.files.get('photo')

    if photo and photo.filename != '':

        filename = secure_filename(
            photo.filename
        )

        filepath = os.path.join(
            app.config['UPLOAD_FOLDER'],
            filename
        )

        photo.save(filepath)

        user.profile_photo = filename

        db.session.commit()

        flash(
            "Profile Photo Uploaded Successfully"
        )

    return redirect(
        url_for('dashboard')
    )

# =========================================================
# JOB PORTAL PAGE
# =========================================================

@app.route('/jobportal')
def jobportal():

    if 'user_id' not in session:

        return redirect(
            url_for('login')
        )

    return render_template(
        'jobportalpage.html'
    )

# =========================================================
# INTERNSHIP PAGE
# =========================================================

@app.route('/internship')
def internship():

    if 'user_id' not in session:

        return redirect(
            url_for('login')
        )

    return render_template(
        'internship.html'
    )

# =========================================================
# COMPANY PAGE
# =========================================================

@app.route('/company')
def company():

    if 'user_id' not in session:

        return redirect(
            url_for('login')
        )

    return render_template(
        'compny.html'
    )

# =========================================================
# FORGOT PASSWORD
# =========================================================

@app.route('/forgot_password')
def forgot_password():

    return render_template(
        'forgot_password.html'
    )

# =========================================================
# LOGOUT
# =========================================================

@app.route('/logout')
def logout():

    session.clear()

    flash(
        "Logged Out Successfully"
    )

    return redirect(
        url_for('login')
    )

# =========================================================
# CREATE DATABASE TABLES
# =========================================================

with app.app_context():

    db.create_all()

# =========================================================
# MAIN
# =========================================================

if __name__ == '__main__':

    app.run(
        debug=True
    )