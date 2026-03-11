from flask import Flask
from flask_cors import CORS
from models import db
from routes import api_routes
import os

def create_app():
    app = Flask(__name__)
    CORS(app) # Allow frontend to communicate with backend

    # Database Configuration for MySQL via XAMPP
    # Default XAMPP settings: user='root', password='', host='localhost', port=3306
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/greenleaf_db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Configure upload folder
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    
    # Initialize SQLAlchemy with the app
    db.init_app(app)

    # Register blueprints (routes)
    app.register_blueprint(api_routes)

    # Create tables if they don't exist
    with app.app_context():
        db.create_all()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
