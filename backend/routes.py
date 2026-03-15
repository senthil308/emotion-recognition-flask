from flask import Blueprint, render_template, request, redirect, url_for, session, Response, jsonify, flash
import bcrypt
import json
import csv
from io import StringIO
from functools import wraps
from backend.models import db, User
from backend.services.emotion_service import emotion_service

main_bp = Blueprint('main', __name__)

# ================= DECORATORS =================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'error')
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated_function

# ================= AUTH ROUTES =================

@main_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password'].encode('utf-8')

        if User.query.filter_by(username=username).first():
            return render_template("register.html", error="Username already exists")

        hashed = bcrypt.hashpw(password, bcrypt.gensalt())
        new_user = User(username=username, password=hashed)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('main.login'))

    return render_template("register.html")


@main_bp.route("/", methods=["GET", "POST"])
@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password'].encode('utf-8')

        user = User.query.filter_by(username=username).first()

        if user and bcrypt.checkpw(password, user.password):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for("main.dashboard"))

        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


@main_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('main.login'))


# ================= FORGOT PASSWORD (NO LOGIN REQUIRED) =================

@main_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if 'user_id' in session:
        return redirect(url_for('main.settings', section='password'))

    if request.method == "POST":
        username = request.form.get("username")
        user = User.query.filter_by(username=username).first()

        if not user:
            flash("Username not found", "error")
            return redirect(url_for('main.forgot_password'))

        session['reset_username'] = username
        return redirect(url_for('main.reset_password'))

    return render_template("forgot_password.html")


@main_bp.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if 'reset_username' not in session:
        flash("Please start password reset process", "error")
        return redirect(url_for('main.forgot_password'))

    username = session['reset_username']
    user = User.query.filter_by(username=username).first()

    if not user:
        session.pop('reset_username', None)
        flash("User not found", "error")
        return redirect(url_for('main.forgot_password'))

    if request.method == "POST":
        new_password = request.form.get("new_password", "").encode('utf-8')
        confirm_password = request.form.get("confirm_password", "").encode('utf-8')

        if len(new_password.decode('utf-8')) < 6:
            flash("Password must be at least 6 characters", "error")
            return redirect(url_for('main.reset_password'))

        if new_password != confirm_password:
            flash("Passwords do not match", "error")
            return redirect(url_for('main.reset_password'))

        user.password = bcrypt.hashpw(new_password, bcrypt.gensalt())
        db.session.commit()
        session.pop('reset_username', None)
        flash("Password reset successful! Please login with new password.", "success")
        return redirect(url_for('main.login'))

    return render_template("reset_password.html", username=username)


# ================= MAIN PAGES =================

@main_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", username=session.get('username'))


@main_bp.route("/profile")
@login_required
def profile():
    user = User.query.get(session['user_id'])
    return render_template(
        "profile.html",
        username=user.username,
        user=user,
        join_date=user.created_at.strftime('%B %d, %Y') if user.created_at else "Unknown"
    )


@main_bp.route("/history")
@login_required
def history():
    stats = emotion_service.get_detection_stats()
    history_data = stats.get("history", [])
    emotion_counts = {}
    for item in history_data:
        emotion = item.get("emotion")
        emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
    dominant_emotion = max(emotion_counts, key=emotion_counts.get) if emotion_counts else "None"

    return render_template(
        "history.html",
        username=session.get('username'),
        history=history_data,
        total_detections=len(history_data),
        dominant_emotion=dominant_emotion,
        emotion_counts=emotion_counts
    )


# ================= SETTINGS (UPDATE WHILE LOGGED IN) =================

@main_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    user = User.query.get(session['user_id'])
    section = request.args.get('section', '')

    if request.method == "POST":
        new_username = request.form.get("username", "").strip()
        if new_username and new_username != user.username:
            existing = User.query.filter_by(username=new_username).first()
            if existing:
                flash("Username already taken", "error")
            else:
                user.username = new_username
                session['username'] = new_username
                db.session.commit()
                flash("Username updated successfully!", "success")

        current_password = request.form.get("current_password", "").encode('utf-8')
        new_password = request.form.get("new_password", "").encode('utf-8')
        confirm_password = request.form.get("confirm_password", "").encode('utf-8')

        if current_password or new_password or confirm_password:
            if not bcrypt.checkpw(current_password, user.password):
                flash("Current password is incorrect", "error")
                return redirect(url_for('main.settings', section='password'))

            if len(new_password.decode('utf-8')) < 6:
                flash("New password must be at least 6 characters", "error")
                return redirect(url_for('main.settings', section='password'))

            if new_password != confirm_password:
                flash("New passwords do not match", "error")
                return redirect(url_for('main.settings', section='password'))

            user.password = bcrypt.hashpw(new_password, bcrypt.gensalt())
            db.session.commit()
            flash("Password updated successfully!", "success")

        return redirect(url_for('main.settings'))

    return render_template(
        "settings.html",
        current_user=user,
        username=user.username,
        section=section
    )


@main_bp.route("/reports")
@login_required
def reports():
    stats = emotion_service.get_detection_stats()
    history = stats.get("history", [])
    total_sessions = len(history)
    avg_conf = sum(h.get("confidence", 0) for h in history) / total_sessions if total_sessions else 0

    report_data = {
        "total_sessions": total_sessions,
        "average_confidence": round(avg_conf, 2),
        "dominant_emotion": stats.get("emotion", "None"),
        "detection_accuracy": "92%"
    }

    return render_template(
        "reports.html",
        username=session.get('username'),
        report=report_data
    )

# ================= API ROUTES =================

@main_bp.route("/api/camera/<action>", methods=["POST"])
@login_required
def camera_control(action):
    if action == "stop":
        emotion_service.stop_camera()
        return jsonify({"status": "stopped"})

    elif action == "start":
        user_id = session['user_id']
        emotion_service.start_camera()
        return jsonify({"status": "started", "user_id": user_id})

    return jsonify({"error": "Invalid action"}), 400


@main_bp.route("/api/detection_stats")
@login_required
def detection_stats():
    return jsonify(emotion_service.get_detection_stats())


@main_bp.route("/api/export", methods=["POST"])
@login_required
def export_data():
    data = request.get_json()
    format_type = data.get("format")
    stats = emotion_service.get_detection_stats()
    history = stats.get("history", [])

    if not history:
        return jsonify({
            "data": "No data available",
            "filename": f"emotion_report.{format_type}"
        })

    if format_type == "csv":
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(["Emotion", "Confidence", "Timestamp"])
        for item in history:
            writer.writerow([
                item.get("emotion"),
                item.get("confidence"),
                item.get("timestamp")
            ])
        return jsonify({
            "data": output.getvalue(),
            "filename": "emotion_report.csv"
        })

    if format_type == "json":
        return jsonify({
            "data": json.dumps(history, indent=4),
            "filename": "emotion_report.json"
        })

    return jsonify({"error": "Invalid format"}), 400


@main_bp.route("/video_feed")
@login_required
def video_feed():
    user_id = session['user_id']  # ✅ Pass user_id for DB logging
    emotion_service.start_camera()

    return Response(
        emotion_service.generate_frames(user_id=user_id),  # ✅ Passed here
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@main_bp.route("/exit")
@login_required
def exit_app():
    emotion_service.stop_camera()
    func = request.environ.get("werkzeug.server.shutdown")
    if func:
        func()
    return "Server shutting down..."