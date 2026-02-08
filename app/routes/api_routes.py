import os
import time
import requests
import numpy as np
from PIL import Image
import io
import logging
from flask import Blueprint, request, jsonify, current_app, session, render_template
from app.utils.database import db
from app.models.prediction import Prediction  # Import the model
from werkzeug.utils import secure_filename

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__)

CLASSES = [
    'Bean', 'Bitter_Gourd', 'Bottle_Gourd and Cucumber', 'Brinjal', 
    'Broccoli and Cauliflower', 'Cabbage', 'Capsicum', 
    'Carrot and Radish', 'Potato', 'Pumpkin', 'Tomato'
]

BASE_URL = "https://ca2-daaa2b04-2423708-andrewpang.onrender.com"

@api_bp.route('/predict', methods=['POST'])
def predict():
    try:
        file = request.files.get('image')
        model_choice = request.form.get('model_choice', 'Engine S')

        if not file:
            return jsonify({"status": "error", "message": "No image uploaded"}), 400

        # Model Mapping
        model_name = "vegetable_101" if model_choice == "Engine X" else "vegetable_23"
        render_url = f"{BASE_URL}/v1/models/{model_name}:predict"
        target_size = 101 if model_name == "vegetable_101" else 23

        # 1. Process Image for Model
        raw_data = file.read()
        img = Image.open(io.BytesIO(raw_data)).convert("L")
        img_resized = img.resize((target_size, target_size))
        img_array = np.array(img_resized).reshape((1, target_size, target_size, 1)).astype("float32")

        # 2. Save Image File to static/uploads (Requirement 7 - for table view)
        filename = secure_filename(f"{int(time.time())}_{file.filename}")
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        img.save(file_path)

        # 3. Model Inference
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
            user_id=session.get('user_id'), # Link to user if logged in (Requirement 8)
            label=result_label,
            confidence=confidence,
            model_used=model_choice,
            image_filename=filename,
            inference_time = latency_ms
        )
        
        db.session.add(new_record)
        db.session.commit() # This saves it to the .db file
        
        logger.info(f"Stored: {result_label} via {model_choice}")

        return jsonify({
            "status": "success",
            "label": result_label,
            "confidence": confidence,
            "model_used": model_choice,
            "latency": latency_ms
        })

    except Exception as e:
        db.session.rollback() # Rollback if DB commit fails
        logger.exception("Prediction failure")
        return jsonify({"status": "error", "message": str(e)}), 500

@api_bp.route('/predict', methods=['GET'])
def predict_page():
    user_id = session.get('user_id')
    records = []
    if user_id:
        records = Prediction.query.filter_by(user_id=user_id).order_by(Prediction.timestamp.desc()).all()
    
    return render_template('predict.html', records=records)
