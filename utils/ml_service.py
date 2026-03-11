import time
import os
import numpy as np

# Lazy load TensorFlow to prevent slowing down Flask startup
model = None
class_names = None

def _load_model():
    global model, class_names
    if model is None:
        import tensorflow as tf
        import os
        backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(backend_dir, 'plant_disease_mobilenet_finetuned.keras')
        model = tf.keras.models.load_model(model_path)
        
        # The user's exact 15 classes from class_names.npy
        class_names = [
            'Pepper bell Bacterial spot', 'Pepper bell healthy',
            'Potato Early blight', 'Potato Late blight', 'Potato healthy',
            'Tomato Bacterial spot', 'Tomato Early blight', 'Tomato Late blight',
            'Tomato Leaf Mold', 'Tomato Septoria leaf spot',
            'Tomato Two-spotted spider mite', 'Tomato Target Spot',
            'Tomato Yellow Leaf Curl Virus', 'Tomato mosaic virus',
            'Tomato healthy'
        ]

def analyze_plant_image(image_path):
    """
    Runs actual inference using the user's fine-tuned MobileNet .keras model.
    """
    _load_model()
    import tensorflow as tf
    from tensorflow.keras.preprocessing import image
    
    # 1. Load and Preprocess Image
    # MobileNet expects 224x224
    img = image.load_img(image_path, target_size=(224, 224))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0) # Add batch dimension (1, 224, 224, 3)
    
    # Preprocess input (MobileNetV2 standard preprocessing usually scales to [-1, 1],
    # but some fine-tuned models differ. Using the built-in function to be safe)
    img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)
    
    # 2. Run Inference
    predictions = model.predict(img_array)
    
    # 3. Get Result
    predicted_class_idx = np.argmax(predictions[0])
    confidence = float(predictions[0][predicted_class_idx] * 100)
    
    raw_disease_name = class_names[predicted_class_idx]
    
    # Clean up the output name for the UI
    disease_name = raw_disease_name.replace('__', ' ').replace('_', ' ').strip()
    is_healthy = 'healthy' in disease_name.lower()
    
    from models import db, DiseaseTreatment
    
    # Query database for specialized treatments
    treatments = []
    try:
        db_treatments = DiseaseTreatment.query.filter_by(disease_name=raw_disease_name).all()
        for t in db_treatments:
            treatments.append({
                "title": t.title,
                "description": t.description,
                "icon_type": t.icon_type
            })
    except Exception as e:
        print(f"Error fetching treatments from DB: {e}")
        
    # Fallback generic treatment if DB is empty or missing this specific disease
    if not treatments:
        if is_healthy:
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
    
    return {
        "disease_name": disease_name,
        "confidence": round(confidence, 1),
        "is_healthy": is_healthy,
        "treatments": treatments
    }
