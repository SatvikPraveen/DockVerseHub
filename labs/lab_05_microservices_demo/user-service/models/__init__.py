# File Location: labs/lab_05_microservices_demo/user-service/models/__init__.py

# Models package. All models share this one SQLAlchemy instance; app.py binds
# it to the Flask app with db.init_app(app).
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
