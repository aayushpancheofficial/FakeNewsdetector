import os
import time
import json
import joblib
import sqlite3
import numpy as np
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
env_local = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
if os.path.exists(env_local):
    load_dotenv(env_local)

from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, jsonify, g
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from database.db import get_db, init_db, log_activity
from train_model import clean_text, MODEL_DIR, DB_PATH

from ai_engine import analyze_text, analyze_image, analyze_video

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "fake_news_detector_super_secret_key_2026_vocational")

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'txt', 'png', 'jpg', 'jpeg', 'webp', 'gif', 'mp4', 'mov', 'avi', 'mkv', 'webm'}
MEDIA_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif', 'mp4', 'mov', 'avi', 'mkv', 'webm'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB Max upload

# Global model and vectorizer placeholders
model = None
vectorizer = None

def load_ml_components():
    global model, vectorizer
    model_path = os.path.join(MODEL_DIR, "model.joblib")
    vectorizer_path = os.path.join(MODEL_DIR, "vectorizer.joblib")
    
    if not (os.path.exists(model_path) and os.path.exists(vectorizer_path)):
        print("ML components not found. Running training pipeline...")
        from train_model import train_and_evaluate
        train_and_evaluate()
        
    model = joblib.load(model_path)
    vectorizer = joblib.load(vectorizer_path)
    print("ML Model & Vectorizer loaded successfully!")

# Ensure DB & ML components are loaded at boot
with app.app_context():
    init_db()
    load_ml_components()

# Decorators for auth
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash("Access denied. Administrator privileges required.", "danger")
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def inspect_media(filepath, extension):
    """Return basic file evidence; metadata cannot prove a photo/video is genuine."""
    details = {"size": os.path.getsize(filepath), "format": extension.upper(), "signals": []}
    if extension in {'png', 'jpg', 'jpeg', 'webp', 'gif'}:
        try:
            from PIL import Image
            with Image.open(filepath) as image:
                details.update({"dimensions": f"{image.width} × {image.height}", "format": image.format or extension.upper()})
                details["signals"].append("Image file decoded successfully")
                exif = image.getexif()
                details["metadata"] = "Camera metadata present" if exif else "No camera metadata found"
        except ImportError:
            details["signals"].append("Install Pillow to inspect image dimensions and metadata")
        except Exception:
            details["signals"].append("File could not be decoded as a valid image")
    else:
        try:
            import cv2
            capture = cv2.VideoCapture(filepath)
            if capture.isOpened():
                frames = capture.get(cv2.CAP_PROP_FRAME_COUNT)
                fps = capture.get(cv2.CAP_PROP_FPS)
                width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
                details["dimensions"] = f"{width} × {height}"
                if fps > 0:
                    details["duration"] = f"{frames / fps:.1f} seconds"
                details["signals"].append("Video stream opened successfully")
                capture.release()
            else:
                details["signals"].append("Video stream could not be decoded; install OpenCV support")
        except ImportError:
            details["signals"].append("Install opencv-python-headless to inspect video properties")
    return details

# ----------------- ROUTES -----------------

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return render_template('register.html')

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('register.html')

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template('register.html')

        conn = get_db()
        cursor = conn.cursor()
        
        # Check existing user
        cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username, email))
        if cursor.fetchone():
            conn.close()
            flash("Username or Email already registered.", "danger")
            return render_template('register.html')

        # Insert user
        password_hash = generate_password_hash(password)
        cursor.execute("INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, 'user')",
                       (username, email, password_hash))
        conn.commit()
        conn.close()

        log_activity(username, "User Registration", f"New account registered: {username}")
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username_or_email = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not username_or_email or not password:
            flash("Please enter both username/email and password.", "danger")
            return render_template('login.html')

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? OR email = ?", (username_or_email, username_or_email))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']

            log_activity(user['username'], "User Login", "Successful authentication")
            flash(f"Welcome back, {user['username']}!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials. Please try again.", "danger")

    return render_template('login.html')

@app.route('/logout')
def logout():
    username = session.get('username', 'Guest')
    log_activity(username, "User Logout", "Session ended")
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    is_admin = session.get('role') == 'admin'

    conn = get_db()
    cursor = conn.cursor()

    if is_admin:
        cursor.execute("SELECT COUNT(*) FROM predictions")
        total_predictions = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM predictions WHERE prediction = 'Fake'")
        fake_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM predictions WHERE prediction = 'Real'")
        real_count = cursor.fetchone()[0]

        cursor.execute("""
            SELECT p.*, u.username 
            FROM predictions p 
            JOIN users u ON p.user_id = u.id 
            ORDER BY p.created_at DESC LIMIT 6
        """)
        recent_predictions = cursor.fetchall()
    else:
        cursor.execute("SELECT COUNT(*) FROM predictions WHERE user_id = ?", (user_id,))
        total_predictions = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM predictions WHERE user_id = ? AND prediction = 'Fake'", (user_id,))
        fake_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM predictions WHERE user_id = ? AND prediction = 'Real'", (user_id,))
        real_count = cursor.fetchone()[0]

        cursor.execute("SELECT * FROM predictions WHERE user_id = ? ORDER BY created_at DESC LIMIT 6", (user_id,))
        recent_predictions = cursor.fetchall()

    # Recent System Activities
    cursor.execute("SELECT * FROM activity_logs ORDER BY created_at DESC LIMIT 5")
    recent_activities = cursor.fetchall()

    conn.close()

    fake_percentage = round((fake_count / total_predictions * 100), 1) if total_predictions > 0 else 0
    real_percentage = round((real_count / total_predictions * 100), 1) if total_predictions > 0 else 0

    return render_template('dashboard.html',
                           total_predictions=total_predictions,
                           fake_count=fake_count,
                           real_count=real_count,
                           fake_percentage=fake_percentage,
                           real_percentage=real_percentage,
                           recent_predictions=recent_predictions,
                           recent_activities=recent_activities)

@app.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    prediction_result = None
    
    # Read Gemini API key from form or session or environment
    gemini_key = request.form.get('gemini_api_key', '').strip() or session.get('gemini_api_key', '') or os.environ.get("GEMINI_API_KEY", "")
    if request.method == 'POST' and request.form.get('save_api_key'):
        session['gemini_api_key'] = gemini_key
        flash("Gemini API Key saved for this session!", "success")
        return redirect(url_for('predict'))

    if request.method == 'POST':
        article_title = request.form.get('article_title', '').strip()
        article_text = request.form.get('article_text', '').strip()
        input_type = 'text'
        uploaded_filename = None
        media_url = None
        ela_url = None
        thumb_url = None
        ai_res = None
        start_time = time.time()

        # Check file upload
        if 'file' in request.files and request.files['file'].filename != '':
            file = request.files['file']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp_prefix = datetime.now().strftime("%Y%m%d%H%M%S_")
                uploaded_filename = timestamp_prefix + filename
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], uploaded_filename)
                file.save(filepath)

                extension = filename.rsplit('.', 1)[-1].lower()
                media_url = url_for('static', filename='uploads/' + uploaded_filename)

                if extension in {'png', 'jpg', 'jpeg', 'webp', 'gif'}:
                    input_type = 'image'
                    article_title = article_title or f"Image Verification: {filename}"
                    article_text = f"Image forensic analysis for file: {filename}"
                    ai_res = analyze_image(filepath, api_key=gemini_key, output_dir=app.config['UPLOAD_FOLDER'])
                    if ai_res.get('ela_preview'):
                        ela_url = url_for('static', filename='uploads/' + ai_res['ela_preview'])

                elif extension in {'mp4', 'mov', 'avi', 'mkv', 'webm'}:
                    input_type = 'video'
                    article_title = article_title or f"Video Verification: {filename}"
                    article_text = f"Video deepfake analysis for file: {filename}"
                    ai_res = analyze_video(filepath, api_key=gemini_key, output_dir=app.config['UPLOAD_FOLDER'])
                    if ai_res.get('thumbnail'):
                        thumb_url = url_for('static', filename='uploads/' + ai_res['thumbnail'])

                else:
                    # Text file
                    input_type = 'file'
                    try:
                        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                            file_content = f.read().strip()
                            if file_content:
                                article_text = file_content
                    except Exception as e:
                        flash(f"Error reading uploaded file: {str(e)}", "danger")
                        return render_template('predict.html', gemini_key=gemini_key)

        # If not media or text from file, run text analysis
        if not ai_res:
            if not article_text:
                flash("Please enter news text or upload a text, image, or video file.", "warning")
                return render_template('predict.html', gemini_key=gemini_key)
            ai_res = analyze_text(article_title, article_text, api_key=gemini_key)

        execution_time = round(time.time() - start_time, 3)

        predicted_label = ai_res.get("prediction", "Fake")
        confidence_val = round(float(ai_res.get("confidence", 75.0)), 1)
        prob_fake = round(float(ai_res.get("prob_fake", 50.0)), 1)
        prob_real = round(float(ai_res.get("prob_real", 50.0)), 1)

        # Save to SQLite DB
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO predictions 
            (user_id, article_title, article_text, prediction, confidence, prob_fake, prob_real, processing_time, input_type, filename)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session['user_id'],
            article_title if article_title else "Untitled News Analysis",
            article_text,
            predicted_label,
            confidence_val,
            round(prob_fake / 100.0, 4),
            round(prob_real / 100.0, 4),
            execution_time,
            input_type,
            uploaded_filename
        ))
        conn.commit()
        conn.close()

        log_activity(session['username'], "Article Prediction", f"Predicted: {predicted_label} ({confidence_val}%) via {ai_res.get('engine', 'AI')}")

        prediction_result = {
            "title": article_title if article_title else "News Verification",
            "text_snippet": article_text[:300] + ("..." if len(article_text) > 300 else ""),
            "full_text": article_text,
            "prediction": predicted_label,
            "confidence": confidence_val,
            "prob_fake": prob_fake,
            "prob_real": prob_real,
            "verdict_title": ai_res.get("verdict_title", "ANALYSIS COMPLETE"),
            "explanation": ai_res.get("explanation", ""),
            "key_facts": ai_res.get("key_facts", []),
            "sources": ai_res.get("sources", []),
            "visual_signals": ai_res.get("visual_signals", []),
            "engine": ai_res.get("engine", "AI Detection Engine"),
            "input_type": input_type,
            "media_url": media_url,
            "ela_url": ela_url,
            "thumb_url": thumb_url,
            "filename": uploaded_filename,
            "processing_time": execution_time
        }

    return render_template('predict.html', result=prediction_result, gemini_key=gemini_key)

@app.route('/history')
@login_required
def history():
    user_id = session['user_id']
    is_admin = session.get('role') == 'admin'
    search_query = request.args.get('q', '').strip()
    filter_label = request.args.get('filter', '').strip()

    conn = get_db()
    cursor = conn.cursor()

    sql = "SELECT p.*, u.username FROM predictions p JOIN users u ON p.user_id = u.id WHERE 1=1"
    params = []

    if not is_admin:
        sql += " AND p.user_id = ?"
        params.append(user_id)

    if search_query:
        sql += " AND (p.article_title LIKE ? OR p.article_text LIKE ?)"
        params.extend([f"%{search_query}%", f"%{search_query}%"])

    if filter_label in ['Fake', 'Real']:
        sql += " AND p.prediction = ?"
        params.append(filter_label)

    sql += " ORDER BY p.created_at DESC"

    cursor.execute(sql, params)
    records = cursor.fetchall()
    conn.close()

    return render_template('history.html', records=records, search_query=search_query, filter_label=filter_label)

@app.route('/history/delete/<int:pred_id>', methods=['POST'])
@login_required
def delete_history_item(pred_id):
    user_id = session['user_id']
    is_admin = session.get('role') == 'admin'

    conn = get_db()
    cursor = conn.cursor()

    if is_admin:
        cursor.execute("DELETE FROM predictions WHERE id = ?", (pred_id,))
    else:
        cursor.execute("DELETE FROM predictions WHERE id = ? AND user_id = ?", (pred_id, user_id))

    conn.commit()
    conn.close()

    log_activity(session['username'], "Delete History", f"Deleted prediction record #{pred_id}")
    flash("Prediction record deleted successfully.", "success")
    return redirect(url_for('history'))

@app.route('/history/clear', methods=['POST'])
@login_required
def clear_history():
    user_id = session['user_id']
    is_admin = session.get('role') == 'admin'

    conn = get_db()
    cursor = conn.cursor()
    if is_admin:
        cursor.execute("DELETE FROM predictions")
    else:
        cursor.execute("DELETE FROM predictions WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

    log_activity(session['username'], "Clear History", "Cleared prediction history")
    flash("All prediction history cleared.", "success")
    return redirect(url_for('history'))

@app.route('/admin')
@login_required
@admin_required
def admin_panel():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()

    cursor.execute("SELECT * FROM model_experiments ORDER BY accuracy DESC")
    models_info = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM predictions")
    total_preds = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT * FROM activity_logs ORDER BY created_at DESC LIMIT 15")
    activities = cursor.fetchall()

    conn.close()

    return render_template('admin.html',
                           users=users,
                           models_info=models_info,
                           total_preds=total_preds,
                           total_users=total_users,
                           activities=activities)

@app.route('/admin/delete_user/<int:uid>', methods=['POST'])
@login_required
@admin_required
def delete_user(uid):
    if uid == session['user_id']:
        flash("You cannot delete your own admin account.", "danger")
        return redirect(url_for('admin_panel'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM users WHERE id = ?", (uid,))
    target_user = cursor.fetchone()

    if target_user:
        uname = target_user['username']
        cursor.execute("DELETE FROM users WHERE id = ?", (uid,))
        conn.commit()
        log_activity(session['username'], "Delete User", f"Deleted user account: {uname}")
        flash(f"User '{uname}' deleted successfully.", "success")

    conn.close()
    return redirect(url_for('admin_panel'))

@app.route('/admin/toggle_role/<int:uid>', methods=['POST'])
@login_required
@admin_required
def toggle_role(uid):
    if uid == session['user_id']:
        flash("You cannot modify your own role.", "danger")
        return redirect(url_for('admin_panel'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT username, role FROM users WHERE id = ?", (uid,))
    u = cursor.fetchone()

    if u:
        new_role = 'user' if u['role'] == 'admin' else 'admin'
        cursor.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, uid))
        conn.commit()
        log_activity(session['username'], "Role Change", f"Changed role of '{u['username']}' to {new_role}")
        flash(f"Updated role for '{u['username']}' to {new_role}.", "info")

    conn.close()
    return redirect(url_for('admin_panel'))

@app.route('/model-info')
@login_required
def model_info():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM model_experiments ORDER BY accuracy DESC")
    models_data = cursor.fetchall()
    conn.close()

    # Load JSON metrics if available
    metrics_file = os.path.join(MODEL_DIR, "model_metrics.json")
    json_metrics = {}
    if os.path.exists(metrics_file):
        with open(metrics_file, 'r') as f:
            json_metrics = json.load(f)

    return render_template('model_info.html', models_data=models_data, json_metrics=json_metrics)

@app.route('/api/stats')
@login_required
def api_stats():
    """Endpoint providing statistical JSON payload for Chart.js dashboards."""
    user_id = session['user_id']
    is_admin = session.get('role') == 'admin'

    conn = get_db()
    cursor = conn.cursor()

    if is_admin:
        cursor.execute("SELECT COUNT(*) FROM predictions WHERE prediction = 'Fake'")
        fake_cnt = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM predictions WHERE prediction = 'Real'")
        real_cnt = cursor.fetchone()[0]

        cursor.execute("""
            SELECT strftime('%Y-%m-%d', created_at) as date,
                   SUM(CASE WHEN prediction = 'Fake' THEN 1 ELSE 0 END) as fake,
                   SUM(CASE WHEN prediction = 'Real' THEN 1 ELSE 0 END) as real
            FROM predictions
            GROUP BY date
            ORDER BY date ASC
            LIMIT 7
        """)
        timeline = cursor.fetchall()
    else:
        cursor.execute("SELECT COUNT(*) FROM predictions WHERE user_id = ? AND prediction = 'Fake'", (user_id,))
        fake_cnt = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM predictions WHERE user_id = ? AND prediction = 'Real'", (user_id,))
        real_cnt = cursor.fetchone()[0]

        cursor.execute("""
            SELECT strftime('%Y-%m-%d', created_at) as date,
                   SUM(CASE WHEN prediction = 'Fake' THEN 1 ELSE 0 END) as fake,
                   SUM(CASE WHEN prediction = 'Real' THEN 1 ELSE 0 END) as real
            FROM predictions
            WHERE user_id = ?
            GROUP BY date
            ORDER BY date ASC
            LIMIT 7
        """, (user_id,))
        timeline = cursor.fetchall()

    conn.close()

    dates = [row['date'] for row in timeline]
    fake_series = [row['fake'] for row in timeline]
    real_series = [row['real'] for row in timeline]

    return jsonify({
        "fake_count": fake_cnt,
        "real_count": real_cnt,
        "timeline_dates": dates,
        "timeline_fake": fake_series,
        "timeline_real": real_series
    })

if __name__ == '__main__':
    print("Starting AI Fake News Detection System web server...")
    port = int(os.environ.get("PORT", 5002))
    try:
        app.run(host='0.0.0.0', port=port, debug=True)
    except OSError:
        print(f"Port {port} in use, launching on port 5001...")
        app.run(host='0.0.0.0', port=5001, debug=True)

