from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
from mysql.connector import Error
import re
import os
from werkzeug.utils import secure_filename
from datetime import datetime
import json
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Use environment variables for configuration
app.secret_key = os.getenv('SECRET_KEY')

# Database configuration from environment variables
db_config = {
    'host': os.getenv('MYSQL_HOST'),
    'user': os.getenv('MYSQL_USER'),
    'password': os.getenv('MYSQL_PASSWORD'),
    'database': os.getenv('MYSQL_DB'),
    'auth_plugin': 'mysql_native_password'
}

# File upload configuration
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}

def get_db_connection():
    """Create and return a database connection"""
    try:
        connection = mysql.connector.connect(**db_config)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
@app.route('/home')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/skills-programs')
def skills_programs():
    return render_template('skills-programs.html')

@app.route('/news')
def news():
    # Fetch news from database
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM news ORDER BY created_at DESC")
        news_items = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('news.html', news=news_items)
    return render_template('news.html', news=[])

@app.route('/register', methods=['GET', 'POST'])
def register():
    message = ''
    if request.method == 'POST' and 'name' in request.form and 'surname' in request.form and 'password' in request.form and 'email' in request.form:
        name = request.form['name']
        surname = request.form['surname']
        password = request.form['password']
        email = request.form['email']
        location = request.form['location']
        gender = request.form['gender']
        age = request.form['age']
        qualifications = request.form['qualifications']
        skills = request.form['skills']
        employment_status = request.form['employment_status']
        
        # Hash the password before storing
        hashed_password = generate_password_hash(password)
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            account = cursor.fetchone()
            
            if account:
                message = 'Account already exists!'
            elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
                message = 'Invalid email address!'
            elif not name or not surname or not password or not email:
                message = 'Please fill out the form!'
            else:
                cursor.execute('INSERT INTO users VALUES (NULL, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NULL)', 
                              (name, surname, email, hashed_password, location, gender, age, qualifications, skills, employment_status))
                conn.commit()
                message = 'You have successfully registered!'
            cursor.close()
            conn.close()
    elif request.method == 'POST':
        message = 'Please fill out the form!'
    return render_template('register.html', message=message)

@app.route('/login', methods=['GET', 'POST'])
def login():
    message = ''
    if request.method == 'POST' and 'email' in request.form and 'password' in request.form:
        email = request.form['email']
        password = request.form['password']
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            user = cursor.fetchone()
            
            if user and check_password_hash(user['password'], password):
                session['loggedin'] = True
                session['userid'] = user['id']
                session['name'] = user['name']
                session['email'] = user['email']
                session['is_admin'] = user.get('is_admin', False)
                
                # Update last login
                cursor.execute('UPDATE users SET last_login = NOW() WHERE id = %s', (user['id'],))
                conn.commit()
                
                message = 'Logged in successfully!'
                cursor.close()
                conn.close()
                
                if session['is_admin']:
                    return redirect(url_for('admin_dashboard'))
                else:
                    return redirect(url_for('profile'))
            else:
                message = 'Please enter correct email/password!'
            cursor.close()
            conn.close()
    return render_template('login.html', message=message)

@app.route('/profile')
def profile():
    if 'loggedin' in session:
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT * FROM users WHERE id = %s', (session['userid'],))
            user = cursor.fetchone()
            
            # Get user's skills program applications
            cursor.execute('SELECT * FROM skills_applications WHERE user_id = %s ORDER BY applied_at DESC', (session['userid'],))
            applications = cursor.fetchall()
            
            cursor.close()
            conn.close()
            return render_template('profile.html', user=user, applications=applications)
    return redirect(url_for('login'))

@app.route('/edit-profile', methods=['GET', 'POST'])
def edit_profile():
    if 'loggedin' in session:
        if request.method == 'POST':
            name = request.form['name']
            surname = request.form['surname']
            location = request.form['location']
            gender = request.form['gender']
            age = request.form['age']
            qualifications = request.form['qualifications']
            skills = request.form['skills']
            employment_status = request.form['employment_status']
            
            conn = get_db_connection()
            if conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute('UPDATE users SET name = %s, surname = %s, location = %s, gender = %s, age = %s, qualifications = %s, skills = %s, employment_status = %s WHERE id = %s', 
                              (name, surname, location, gender, age, qualifications, skills, employment_status, session['userid']))
                conn.commit()
                cursor.close()
                conn.close()
                flash('Profile updated successfully!', 'success')
                return redirect(url_for('profile'))
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT * FROM users WHERE id = %s', (session['userid'],))
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            return render_template('edit-profile.html', user=user)
    return redirect(url_for('login'))

@app.route('/change-password', methods=['GET', 'POST'])
def change_password():
    if 'loggedin' in session:
        if request.method == 'POST':
            current_password = request.form['current_password']
            new_password = request.form['new_password']
            confirm_password = request.form['confirm_password']
            
            conn = get_db_connection()
            if conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute('SELECT * FROM users WHERE id = %s', (session['userid'],))
                user = cursor.fetchone()
                
                if not user or not check_password_hash(user['password'], current_password):
                    flash('Current password is incorrect!', 'error')
                elif new_password != confirm_password:
                    flash('New passwords do not match!', 'error')
                else:
                    # Hash the new password before storing
                    hashed_new_password = generate_password_hash(new_password)
                    cursor.execute('UPDATE users SET password = %s WHERE id = %s', (hashed_new_password, session['userid']))
                    conn.commit()
                    flash('Password changed successfully!', 'success')
                    cursor.close()
                    conn.close()
                    return redirect(url_for('profile'))
                cursor.close()
                conn.close()
        
        return render_template('change-password.html')
    return redirect(url_for('login'))

@app.route('/change-email', methods=['GET', 'POST'])
def change_email():
    if 'loggedin' in session:
        if request.method == 'POST':
            new_email = request.form['new_email']
            password = request.form['password']
            
            conn = get_db_connection()
            if conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute('SELECT * FROM users WHERE id = %s', (session['userid'],))
                user = cursor.fetchone()
                
                if not user or not check_password_hash(user['password'], password):
                    flash('Password is incorrect!', 'error')
                elif not re.match(r'[^@]+@[^@]+\.[^@]+', new_email):
                    flash('Invalid email address!', 'error')
                else:
                    cursor.execute('SELECT * FROM users WHERE email = %s AND id != %s', (new_email, session['userid']))
                    existing_user = cursor.fetchone()
                    
                    if existing_user:
                        flash('Email already exists!', 'error')
                    else:
                        cursor.execute('UPDATE users SET email = %s WHERE id = %s', (new_email, session['userid']))
                        conn.commit()
                        session['email'] = new_email
                        flash('Email changed successfully!', 'success')
                        cursor.close()
                        conn.close()
                        return redirect(url_for('profile'))
                cursor.close()
                conn.close()
        
        return render_template('change-email.html')
    return redirect(url_for('login'))

@app.route('/apply-skills-program/<int:program_id>', methods=['GET', 'POST'])
def apply_skills_program(program_id):
    if 'loggedin' in session:
        if request.method == 'POST':
            # Handle file uploads
            documents = []
            for file_key in request.files:
                file = request.files[file_key]
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    documents.append(filename)
            
            conn = get_db_connection()
            if conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute('INSERT INTO skills_applications (user_id, program_id, documents, applied_at) VALUES (%s, %s, %s, NOW())', 
                              (session['userid'], program_id, json.dumps(documents)))
                conn.commit()
                cursor.close()
                conn.close()
                flash('Application submitted successfully!', 'success')
                return redirect(url_for('profile'))
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT * FROM skills_programs WHERE id = %s', (program_id,))
            program = cursor.fetchone()
            cursor.close()
            conn.close()
            return render_template('apply-skills-program.html', program=program)
    return redirect(url_for('login'))

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'loggedin' in session and session.get('is_admin'):
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            
            # Get total users
            cursor.execute('SELECT COUNT(*) as total_users FROM users WHERE is_admin = 0')
            total_users = cursor.fetchone()['total_users']
            
            # Get users by location
            cursor.execute('SELECT location, COUNT(*) as count FROM users WHERE is_admin = 0 GROUP BY location')
            users_by_location = cursor.fetchall()
            
            # Get users by employment status
            cursor.execute('SELECT employment_status, COUNT(*) as count FROM users WHERE is_admin = 0 GROUP BY employment_status')
            users_by_employment = cursor.fetchall()
            
            # Get recent registrations
            cursor.execute('SELECT * FROM users WHERE is_admin = 0 ORDER BY registered_at DESC LIMIT 10')
            recent_users = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return render_template('admin/dashboard.html', 
                                 total_users=total_users,
                                 users_by_location=users_by_location,
                                 users_by_employment=users_by_employment,
                                 recent_users=recent_users)
    return redirect(url_for('login'))

@app.route('/admin/reports')
def admin_reports():
    if 'loggedin' in session and session.get('is_admin'):
        report_type = request.args.get('type', 'demographic')
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            
            if report_type == 'demographic':
                cursor.execute('''
                    SELECT location, gender, age, employment_status, COUNT(*) as count 
                    FROM users 
                    WHERE is_admin = 0 
                    GROUP BY location, gender, age, employment_status
                ''')
                data = cursor.fetchall()
            elif report_type == 'login_activity':
                cursor.execute('''
                    SELECT name, surname, email, last_login 
                    FROM users 
                    WHERE is_admin = 0 
                    ORDER BY last_login DESC
                ''')
                data = cursor.fetchall()
            elif report_type == 'skills_applications':
                cursor.execute('''
                    SELECT sp.name as program_name, COUNT(sa.id) as application_count
                    FROM skills_applications sa
                    JOIN skills_programs sp ON sa.program_id = sp.id
                    GROUP BY sa.program_id
                ''')
                data = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return render_template('admin/reports.html', data=data, report_type=report_type)
    return redirect(url_for('login'))

# Temporary route to migrate existing passwords (run once then remove)
@app.route('/migrate-passwords')
def migrate_passwords():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT id, password FROM users')
        users = cursor.fetchall()
        
        for user in users:
            # Check if password is already hashed (werkzeug hashes start with specific patterns)
            if not user['password'].startswith(('pbkdf2:', 'sha256$', 'bcrypt$')):
                hashed_password = generate_password_hash(user['password'])
                cursor.execute('UPDATE users SET password = %s WHERE id = %s', (hashed_password, user['id']))
        
        conn.commit()
        cursor.close()
        conn.close()
        return 'Passwords migrated successfully!'
    return 'Migration failed!'

@app.route('/logout')
def logout():
    session.pop('loggedin', None)
    session.pop('userid', None)
    session.pop('name', None)
    session.pop('email', None)
    session.pop('is_admin', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    app.run(debug=True)