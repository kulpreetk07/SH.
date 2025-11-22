import os

BASE_DIR = os.path.join(os.path.abspath(os.path.dirname(__file__)))

class Config:
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'instance.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
