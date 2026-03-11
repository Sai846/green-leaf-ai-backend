import os
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from werkzeug.utils import secure_filename
from models import db, DiagnosisHistory, User, Plant
from utils.ml_service import analyze_plant_image

api_routes = Blueprint('api_routes', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@api_routes.route('/uploads/<path:filename>')
def serve_upload(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@api_routes.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "success", "message": "Backend is running!"})

@api_routes.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'status': 'error', 'message': 'Missing required fields'}), 400
        
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'status': 'error', 'message': 'Email already registered'}), 409
        
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'status': 'error', 'message': 'Username already taken'}), 409
        
    new_user = User(username=data['username'], email=data['email'])
    new_user.set_password(data['password'])
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({'status': 'success', 'message': 'User registered successfully', 'user': new_user.to_dict()}), 201

@api_routes.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'status': 'error', 'message': 'Missing email or password'}), 400
        
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'status': 'error', 'message': 'Invalid email or password'}), 401
        
    return jsonify({'status': 'success', 'message': 'Login successful', 'user': user.to_dict()}), 200

@api_routes.route('/plants', methods=['GET', 'POST'])
def manage_plants():
    if request.method == 'GET':
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'status': 'error', 'message': 'User ID is required'}), 400
            
        plants = Plant.query.filter_by(user_id=user_id).order_by(Plant.created_at.desc()).all()
        return jsonify({
            'status': 'success',
            'data': [plant.to_dict() for plant in plants]
        })
        
    elif request.method == 'POST':
        # Can handle either JSON or form-data (if they upload an image for the plant)
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form.to_dict()
            
        user_id = data.get('user_id')
        name = data.get('name')
        
        if not user_id or not name:
            return jsonify({'status': 'error', 'message': 'User ID and Plant Name are required'}), 400
            
        new_plant = Plant(
            user_id=user_id,
            name=name,
            location=data.get('location'),
            water_frequency_days=data.get('water_frequency_days')
        )
        
        # Override created_at if provided (for backdating when adding a plant)
        if data.get('created_at'):
            try:
                from datetime import datetime
                # Expecting format similar to '2026-02-21' or '2026-02-21 14:30:00'
                date_str = data.get('created_at')
                if len(date_str) == 10:
                    new_plant.created_at = datetime.strptime(date_str, '%Y-%m-%d')
                else:
                    new_plant.created_at = datetime.fromisoformat(date_str)
            except Exception as e:
                print(f"Error parsing created_at date: {e}")
        
        # Handle optional plant image upload
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                import uuid
                unique_filename = f"plant_{uuid.uuid4()}_{filename}"
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
                file.save(filepath)
                new_plant.image_path = f"uploads/{unique_filename}"
                
        db.session.add(new_plant)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': 'Plant added successfully',
            'plant': new_plant.to_dict()
        }), 201

@api_routes.route('/diagnose', methods=['POST'])
def diagnose_plant():
    if 'image' not in request.files:
        return jsonify({"status": "error", "message": "No image part in the request"}), 400
    
    file = request.files['image']
    user_id = request.form.get('user_id') # Get optional user_id
    
    if file.filename == '':
        return jsonify({"status": "error", "message": "No selected file"}), 400
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Ensure unique filename
        import uuid
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        
        file.save(filepath)
        
        # Call the ML Model (mock for now)
        diagnosis_result = analyze_plant_image(filepath)
        
        # Save history to Database
        new_history = DiagnosisHistory(
            user_id=user_id if user_id else None,
            image_path=f"uploads/{unique_filename}",
            disease_name=diagnosis_result['disease_name'],
            confidence=diagnosis_result['confidence']
        )
        db.session.add(new_history)
        db.session.commit()
        
        return jsonify({
            "status": "success",
            "message": "Diagnosis completed",
            "data": diagnosis_result,
            "history_id": new_history.id
        })
        
    return jsonify({"status": "error", "message": "Invalid file type"}), 400

@api_routes.route('/history', methods=['GET'])
def get_diagnosis_history():
    user_id = request.args.get('user_id')
    from models import DiseaseTreatment
    
    if user_id:
        # Filter history by user id if provided
        histories = DiagnosisHistory.query.filter_by(user_id=user_id).order_by(DiagnosisHistory.created_at.desc()).all()
    else:
        # Backward compatibility for non-logged in users (or admin view)
        histories = DiagnosisHistory.query.order_by(DiagnosisHistory.created_at.desc()).all()
        
    history_data = []
    for history in histories:
        h_dict = history.to_dict()
        
        # Attach dynamic treatments
        treatments = []
        if history.disease_name:
            db_treatments = DiseaseTreatment.query.filter_by(disease_name=history.disease_name).all()
            for t in db_treatments:
                treatments.append({
                    "title": t.title,
                    "description": t.description,
                    "icon_type": t.icon_type
                })
        
        # Fallback if db missing
        if not treatments:
            if 'healthy' in (history.disease_name or '').lower():
                treatments.append({
                    "title": "Keep it up!",
                    "description": "Your plant looks healthy, keep maintaining a good watering schedule.",
                    "icon_type": "sprout"
                })
            else:
                treatments.append({
                    "title": "General Care",
                    "description": "Ensure proper watering, sunlight, and air circulation. Remove affected areas if necessary.",
                    "icon_type": "leaf"
                })
        
        h_dict['treatments'] = treatments
        history_data.append(h_dict)
        
    return jsonify({
        "status": "success",
        "data": history_data
    })

@api_routes.route('/plants/<int:plant_id>', methods=['PUT', 'DELETE'])
def manage_single_plant(plant_id):
    plant = Plant.query.get(plant_id)
    if not plant:
        return jsonify({'status': 'error', 'message': 'Plant not found'}), 404
        
    if request.method == 'PUT':
        # Can handle JSON or form-data
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form.to_dict()
            
        if 'name' in data and data['name'].strip():
            plant.name = data['name'].strip()
            
        if 'location' in data:
            plant.location = data['location'].strip()
            
        if 'water_frequency_days' in data:
            plant.water_frequency_days = data['water_frequency_days']
            
        if 'created_at' in data and data['created_at'].strip():
            try:
                from datetime import datetime
                date_str = data['created_at'].strip()
                if len(date_str) == 10:
                    plant.created_at = datetime.strptime(date_str, '%Y-%m-%d')
                else:
                    plant.created_at = datetime.fromisoformat(date_str)
            except Exception as e:
                print(f"Error parsing created_at date in PUT: {e}")
                
        # Handle optional plant image update
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                # Delete old image if it exists
                if plant.image_path and os.path.exists(plant.image_path):
                    try:
                        os.remove(plant.image_path)
                    except Exception as e:
                        print(f"Error deleting old image: {e}")
                
                filename = secure_filename(file.filename)
                import uuid
                unique_filename = f"plant_{uuid.uuid4()}_{filename}"
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
                file.save(filepath)
                plant.image_path = f"uploads/{unique_filename}"
                
        db.session.commit()
        return jsonify({
            'status': 'success',
            'message': 'Plant updated successfully',
            'plant': plant.to_dict()
        })
        
    elif request.method == 'DELETE':
        # Delete associated image if it exists
        if plant.image_path and os.path.exists(plant.image_path):
            try:
                os.remove(plant.image_path)
            except Exception as e:
                print(f"Error deleting image: {e}")
                
        db.session.delete(plant)
        db.session.commit()
        return jsonify({'status': 'success', 'message': 'Plant deleted successfully'})

@api_routes.route('/history/<int:history_id>', methods=['DELETE'])
def delete_history(history_id):
    history = DiagnosisHistory.query.get(history_id)
    if not history:
        return jsonify({'status': 'error', 'message': 'History record not found'}), 404
        
    # Delete associated image if it exists
    if history.image_path and os.path.exists(history.image_path):
        try:
            os.remove(history.image_path)
        except Exception as e:
            print(f"Error deleting image: {e}")
            
    db.session.delete(history)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'History record deleted successfully'})

@api_routes.route('/user/<int:user_id>', methods=['GET'])
def get_user_profile(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({'status': 'error', 'message': 'User not found'}), 404
        
    user_dict = user.to_dict()
    # Calculate dynamic counts
    plants_count = Plant.query.filter_by(user_id=user_id).count()
    scans_count = DiagnosisHistory.query.filter_by(user_id=user_id).count()
    
    user_dict['plants_count'] = plants_count
    user_dict['scans_count'] = scans_count
        
    return jsonify({
        'status': 'success',
        'data': user_dict
    })

@api_routes.route('/user/<int:user_id>', methods=['PUT'])
def update_user_profile(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({'status': 'error', 'message': 'User not found'}), 404
        
    if request.is_json:
        data = request.get_json()
    else:
        # Support multipart/form-data for image uploads
        data = request.form.to_dict()
        
    if not data and not request.files:
        return jsonify({'status': 'error', 'message': 'No data provided'}), 400
        
    # Update username if provided
    if 'username' in data and data['username'].strip():
        # Check if new username is already taken by someone else
        existing_user = User.query.filter_by(username=data['username'].strip()).first()
        if existing_user and existing_user.id != user_id:
            return jsonify({'status': 'error', 'message': 'Username already taken'}), 409
        user.username = data['username'].strip()
        
    # Update email if provided
    if 'email' in data and data['email'].strip():
        # Check if new email is already taken by someone else
        existing_user = User.query.filter_by(email=data['email'].strip()).first()
        if existing_user and existing_user.id != user_id:
            return jsonify({'status': 'error', 'message': 'Email already registered'}), 409
        user.email = data['email'].strip()
        
    # Update phone number
    if 'phone_number' in data:
        user.phone_number = data['phone_number'].strip()
        
    # Update location
    if 'location' in data:
        user.location = data['location'].strip()

    # Handle profile image upload
    if 'profile_image' in request.files:
        file = request.files['profile_image']
        if file and file.filename != '' and allowed_file(file.filename):
            # Delete old image if it exists
            if user.profile_image_path and os.path.exists(user.profile_image_path):
                try:
                    os.remove(user.profile_image_path)
                except Exception as e:
                    print(f"Error deleting old profile image: {e}")
            
            filename = secure_filename(file.filename)
            import uuid
            unique_filename = f"user_{user.id}_{uuid.uuid4()}_{filename}"
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            user.profile_image_path = f"uploads/{unique_filename}"
        
    # Handle password update (from JSON or Form)
    if 'password' in data and data['password'].strip() != '':
        user.set_password(data['password'])
        
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'message': 'Profile updated successfully',
        'data': user.to_dict()
    })

@api_routes.route('/user/<int:user_id>/change-password', methods=['PUT'])
def change_password(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({'status': 'error', 'message': 'User not found'}), 404
        
    data = request.get_json()
    if not data or 'current_password' not in data or 'new_password' not in data:
        return jsonify({'status': 'error', 'message': 'Both current and new passwords are required'}), 400
        
    # Verify current password
    if not user.check_password(data['current_password']):
        return jsonify({'status': 'error', 'message': 'Incorrect current password'}), 401
        
    # Set the new password
    if data['new_password'].strip() == '':
        return jsonify({'status': 'error', 'message': 'New password cannot be empty'}), 400
        
    user.set_password(data['new_password'])
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'message': 'Password updated successfully'
    })

