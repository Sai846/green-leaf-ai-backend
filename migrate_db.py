from app import create_app
from models import db
from sqlalchemy import text

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        try:
            # Execute raw SQL using SQLAlchemy
            db.session.execute(text("ALTER TABLE users ADD COLUMN phone_number VARCHAR(20)"))
            print("Added phone_number column successfully.")
        except Exception as e:
            print(f"phone_number column might already exist: {e}")
            
        try:
            db.session.execute(text("ALTER TABLE users ADD COLUMN location VARCHAR(100)"))
            print("Added location column successfully.")
        except Exception as e:
            print(f"location column might already exist: {e}")
            
        try:
            db.session.execute(text("ALTER TABLE users ADD COLUMN profile_image_path VARCHAR(255)"))
            print("Added profile_image_path column successfully.")
        except Exception as e:
            print(f"profile_image_path column might already exist: {e}")
            
        db.session.commit()
        print("Migration complete!")
