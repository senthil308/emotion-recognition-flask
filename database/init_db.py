import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.models import db
from backend.config import Config
from flask import Flask

def init_database():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        print("Database initialized successfully!")
        print(f"Location: {Config.SQLALCHEMY_DATABASE_URI}")

if __name__ == "__main__":
    init_database()
