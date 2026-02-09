import os
import time
import requests
import numpy as np
from PIL import Image
import io
import logging
from flask import Blueprint, request, jsonify, current_app, session, render_template
from app.utils.database import db
from app.models.prediction import Prediction
from werkzeug.utils import secure_filename

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__)

# 1. Define the class list matching the application domain
CLASSES = [
    'Bean', 'Bitter_Gourd', 'Bottle Gourd and Cucumber', 'Brinjal', 
    'Broccoli and Cauliflower', 'Cabbage', 'Capsicum', 
    'Carrot and Radish', 'Potato', 'Pumpkin', 'Tomato'
]

# 2. Configuration for Dockerized Model Serving
BASE_URL = "https://ca2-daaa2b04-2423708-andrewpang.onrender.com"

@api_bp.route('/predict', methods=['POST'])
def predict():
    try:
        file = request.files.get('image')
        model_choice = request.form.get('model_choice', 'Engine S')

        if not file:
            return jsonify({"status": "error", "message": "No image uploaded"}), 400

        # Read raw bytes immediately to preserve the original unprocessed image
        raw_data = file.read()

        # 1. SAVE THE ORIGINAL UNPROCESSED IMAGE (Requirement 7)
        filename = secure_filename(f"{int(time.time())}_{file.filename}")
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        
        # Save the exact binary data uploaded by the user to disk
        with open(file_path, "wb") as f:
            f.write(raw_data)

        # 2. PREPROCESS A COPY FOR THE DEEP LEARNING MODEL
        # Requirement 2: Map UI selection to specific Dockerized models
        model_name = "vegetable_101" if model_choice == "Engine X" else "vegetable_23"
        render_url = f"{BASE_URL}/v1/models/{model_name}:predict"
        target_size = 101 if model_name == "vegetable_101" else 23

        # Create image object from raw bytes for inference processing
        img = Image.open(io.BytesIO(raw_data)).convert("L")  # Grayscale conversion for model
        img_resized = img.resize((target_size, target_size))
        img_array = np.array(img_resized).reshape((1, target_size, target_size, 1)).astype("float32")

        # 3. PERFORM MODEL INFERENCE
        payload = {"instances": img_array.tolist()}
        start_time = time.time()
        response = requests.post(render_url, json=payload, timeout=20)
        latency_ms = int((time.time() - start_time) * 1000)

        if response.status_code != 200:
            return jsonify({"status": "error", "message": "Model server error"}), 500

        predictions = response.json()["predictions"][0]
        class_idx = int(np.argmax(predictions))
        result_label = CLASSES[class_idx]
        confidence = float(predictions[class_idx])

        # 4. STORE IN DATABASE (Requirement 6)
        new_record = Prediction(
            user_id=session.get('user_id'), # Requirement 8: Link to authenticated session
            label=result_label,
            confidence=confidence,
            model_used=model_choice,
            image_filename=filename,        # Reference to the original saved image
            inference_time=latency_ms
        )
        
        db.session.add(new_record)
        db.session.commit()
        
        logger.info(f"Stored: {result_label} via {model_choice}")

        return jsonify({
            "status": "success",
            "label": result_label,
            "confidence": confidence,
            "model_used": model_choice,
            "latency": latency_ms
        })

    except Exception as e:
        db.session.rollback()
        logger.exception("Prediction failure")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/predict', methods=['GET'])
def predict_page():
    """Requirement 7: Present the prediction history in table form."""
    user_id = session.get('user_id')
    records = []
    if user_id:
        # Retrieve history specifically for the logged-in user
        records = Prediction.query.filter_by(user_id=user_id).order_by(Prediction.timestamp.desc()).all()
    
    return render_template('predict.html', records=records)