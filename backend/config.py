import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

class Config:
    SECRET_KEY = 'secretkey123'
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "database", "emotion_app.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = True