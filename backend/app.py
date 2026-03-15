from flask import Flask, send_from_directory
from backend.config import Config
from backend.models import db
from backend.routes import main_bp
from backend.services.emotion_service import emotion_service  # ✅ Import singleton
import os

def create_app():
    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

    # Ensure database directory exists
    database_dir = os.path.join(base_dir, 'database')
    os.makedirs(database_dir, exist_ok=True)

    # Correct template and static folder paths
    template_dir = os.path.join(base_dir, 'frontend', 'templates')
    static_dir = os.path.join(base_dir, 'frontend', 'static')

    print(f"Template folder: {template_dir}")
    print(f"Static folder: {static_dir}")

    app = Flask(
        __name__,
        template_folder=template_dir,
        static_folder=static_dir,
        static_url_path='/static'
    )
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)

    # Register blueprints
    app.register_blueprint(main_bp)

    # Create tables within app context
    with app.app_context():
        db.create_all()
        print(f"Database ready at: {Config.SQLALCHEMY_DATABASE_URI}")

    # ✅ Assign Flask app to emotion_service AFTER app is fully created
    emotion_service.app = app

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)