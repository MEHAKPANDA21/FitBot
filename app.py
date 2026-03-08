from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from fitbot import FitBot, FitnessLevel, WorkoutType
from ai_features import FitBotAI, ProgressTracker, create_smart_workout_plan
import sqlite3
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.secret_key = 'fitbot_secret_key_2024'

fitbot = FitBot()
ai = FitBotAI()

def get_user_from_db(user_id):
    """Get user data from database"""
    conn = sqlite3.connect(fitbot.db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user

def get_user_workouts(user_id, days=7):
    """Get recent workouts for a user"""
    conn = sqlite3.connect(fitbot.db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    since = datetime.now() - timedelta(days=days)
    cursor.execute('''
        SELECT * FROM workout_history 
        WHERE user_id = ? AND completed_at > ? 
        ORDER BY completed_at DESC
    ''', (user_id, since.isoformat()))
    workouts = cursor.fetchall()
    conn.close()
    return workouts

def get_today_water_intake(user_id):
    """Get water intake for today"""
    conn = sqlite3.connect(fitbot.db_path)
    cursor = conn.cursor()
    today = datetime.now().date()
    cursor.execute('''
        SELECT COALESCE(SUM(amount_ml), 0) as total 
        FROM water_intake 
        WHERE user_id = ? AND DATE(recorded_at) = ?
    ''', (user_id, today))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

def get_water_history(user_id, days=7):
    """Get water intake history"""
    conn = sqlite3.connect(fitbot.db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    since = datetime.now() - timedelta(days=days)
    cursor.execute('''
        SELECT * FROM water_intake 
        WHERE user_id = ? AND recorded_at > ? 
        ORDER BY recorded_at DESC
    ''', (user_id, since.isoformat()))
    history = cursor.fetchall()
    conn.close()
    return history

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('register'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.form
        user_id = fitbot.create_user_profile(
            name=data['name'],
            age=int(data['age']),
            weight=float(data['weight']),
            height=float(data['height']),
            fitness_level=data['fitness_level'],
            goals=data.getlist('goals')
        )
        session['user_id'] = user_id
        session['user_name'] = data['name']
        return redirect(url_for('dashboard'))
    
    return render_template('register.html', fitness_levels=[level.value for level in FitnessLevel])

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_id = int(request.form['user_id'])
        name = request.form['name']
        gender = request.form['gender']
        user = get_user_from_db(user_id)
        
        if user:
            session['user_id'] = user['user_id']
            session['user_name'] = name
            session['user_gender'] = gender
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='User not found')
    
    return render_template('login.html')

@app.route('/forgot-user-id', methods=['GET', 'POST'])
def forgot_user_id():
    user_info = None
    error = None
    
    if request.method == 'POST':
        name = request.form['name'].strip()
        conn = sqlite3.connect(fitbot.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT user_id, name FROM users WHERE LOWER(name) = LOWER(?)', (name,))
        user_info = cursor.fetchone()
        conn.close()
        
        if not user_info:
            error = f'No user found with name "{name}"'
    
    return render_template('forgot_user_id.html', user_info=user_info, error=error)

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('register'))
    
    user_id = session['user_id']
    user = get_user_from_db(user_id)
    recent_workouts = get_user_workouts(user_id, days=7)
    today_water = get_today_water_intake(user_id)
    
    # Calculate stats
    total_workouts = len(recent_workouts)
    total_calories = sum(w['calories_burned'] for w in recent_workouts if w['calories_burned'])
    
    return render_template('dashboard.html', 
                         user=user,
                         total_workouts=total_workouts,
                         total_calories=total_calories,
                         recent_workouts=recent_workouts,
                         today_water=today_water)

@app.route('/generate-plan')
def generate_plan():
    if 'user_id' not in session:
        return redirect(url_for('register'))
    
    user_id = session['user_id']
    user = get_user_from_db(user_id)
    
    weekly_plan = create_smart_workout_plan(fitbot, ai, user_id, week_number=1)
    
    return render_template('workout_plan.html', 
                         user=user,
                         weekly_plan=weekly_plan)

@app.route('/start-workout/<int:day>')
def start_workout(day):
    if 'user_id' not in session:
        return redirect(url_for('register'))
    
    user_id = session['user_id']
    user = get_user_from_db(user_id)
    
    weekly_plan = create_smart_workout_plan(fitbot, ai, user_id, week_number=1)
    today_class = weekly_plan[day-1]
    
    return render_template('workout_session.html',
                         user=user,
                         day=day,
                         workout_data=today_class)

@app.route('/api/log-workout', methods=['POST'])
def log_workout():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    user_id = session['user_id']
    
    fitbot.log_workout(
        user_id=user_id,
        workout_type=data['workout_type'],
        duration=data['duration'],
        calories_burned=data['calories_burned'],
        exercises=data['exercises']
    )
    
    return jsonify({'success': True, 'message': 'Workout logged!'})

@app.route('/progress')
def progress():
    if 'user_id' not in session:
        return redirect(url_for('register'))
    
    user_id = session['user_id']
    user = get_user_from_db(user_id)
    recent_workouts = get_user_workouts(user_id, days=30)
    
    # Generate progress report
    tracker = ProgressTracker()
    
    # Calculate metrics
    workout_count = len(recent_workouts)
    total_calories = sum(w['calories_burned'] for w in recent_workouts if w['calories_burned'])
    avg_duration = sum(w['duration'] for w in recent_workouts if w['duration']) / max(1, workout_count)
    
    progress_report = tracker.generate_progress_report({
        'weight_change': -2.5,
        'weight_change_percent': -3.8,
        'consistency_score': min(100, (workout_count / 4) * 100),
        'endurance_improvement': 10
    })
    
    return render_template('progress.html',
                         user=user,
                         workout_count=workout_count,
                         total_calories=total_calories,
                         avg_duration=avg_duration,
                         recent_workouts=recent_workouts,
                         progress_report=progress_report)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('register'))
    
    user_id = session['user_id']
    user = get_user_from_db(user_id)
    
    if request.method == 'POST':
        # Update profile
        conn = sqlite3.connect(fitbot.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE users 
            SET name=?, age=?, weight=?, height=?, fitness_level=?, goals=?
            WHERE user_id=?
        ''', (
            request.form['name'],
            request.form['age'],
            request.form['weight'],
            request.form['height'],
            request.form['fitness_level'],
            str(request.form.getlist('goals')),
            user_id
        ))
        conn.commit()
        conn.close()
        
        session['user_name'] = request.form['name']
        user = get_user_from_db(user_id)
    
    return render_template('profile.html',
                         user=user,
                         fitness_levels=[level.value for level in FitnessLevel])

@app.route('/water')
def water():
    if 'user_id' not in session:
        return redirect(url_for('register'))
    
    user_id = session['user_id']
    user = get_user_from_db(user_id)
    today_water = get_today_water_intake(user_id)
    water_history = get_water_history(user_id, days=7)
    
    return render_template('water.html',
                         user=user,
                         today_water=today_water,
                         water_history=water_history)

@app.route('/api/add-water', methods=['POST'])
def add_water():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    user_id = session['user_id']
    
    conn = sqlite3.connect(fitbot.db_path)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO water_intake (user_id, amount_ml, recorded_at)
        VALUES (?, ?, ?)
    ''', (user_id, data['amount_ml'], datetime.now()))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Water intake logged!'})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('register'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
