from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone_number = db.Column(db.String(20), nullable=True)
    location = db.Column(db.String(100), nullable=True)
    profile_image_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to histories
    histories = db.relationship('DiagnosisHistory', backref='user', lazy=True)
    # Relationship to plants
    plants = db.relationship('Plant', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'phone_number': self.phone_number,
            'location': self.location,
            'profile_image_path': self.profile_image_path,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Plant(db.Model):
    __tablename__ = 'plants'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    species = db.Column(db.String(100), nullable=True)
    location = db.Column(db.String(100), nullable=True)
    water_frequency_days = db.Column(db.Integer, nullable=True)
    last_watered_date = db.Column(db.DateTime, nullable=True)
    image_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'species': self.species,
            'location': self.location,
            'water_frequency_days': self.water_frequency_days,
            'last_watered_date': self.last_watered_date.isoformat() if self.last_watered_date else None,
            'image_path': self.image_path,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class DiagnosisHistory(db.Model):
    __tablename__ = 'diagnosis_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True) # made nullable=True for backwards compatibility with existing records
    image_path = db.Column(db.String(255), nullable=False)
    disease_name = db.Column(db.String(100), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'image_path': self.image_path,
            'disease_name': self.disease_name,
            'confidence': self.confidence,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class DiseaseTreatment(db.Model):
    __tablename__ = 'disease_treatments'
    
    id = db.Column(db.Integer, primary_key=True)
    disease_name = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon_type = db.Column(db.String(50), nullable=False, default='sprout') # water, leaf, sprout

    def to_dict(self):
        return {
            'id': self.id,
            'disease_name': self.disease_name,
            'title': self.title,
            'description': self.description,
            'icon_type': self.icon_type
        }
