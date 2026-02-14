import os
import time
import io
import logging
import requests
import numpy as np
from PIL import Image
from flask import Blueprint, request, jsonify, current_app, session, render_template
from werkzeug.utils import secure_filename

from app.utils.database import db
from app.models.prediction import Prediction


# ----------------------------
# Configure Logging
# ----------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ----------------------------
# Blueprint Initialization
# ----------------------------
api_bp = Blueprint('api', __name__)


# ----------------------------
# Application Constants
# ----------------------------

# Class labels for prediction output
CLASSES = [
    'Bean', 'Bitter_Gourd', 'Bottle Gourd and Cucumber', 'Brinjal',
    'Broccoli and Cauliflower', 'Cabbage', 'Capsicum',
    'Carrot and Radish', 'Potato', 'Pumpkin', 'Tomato'
]

# Base URL for Dockerized model server
BASE_URL = "https://ca2-daaa2b04-2423708-andrewpang.onrender.com"


# ----------------------------
# Routes
# ----------------------------

@api_bp.route('/predict', methods=['POST'])
def predict():
    """
    Handles prediction requests:
    1. Saves the raw uploaded image
    2. Preprocesses image for model inference
    3. Sends to Dockerized model server
    4. Stores prediction in the database
    """
    try:
        # ----------------------------
        # Step 0: Validate Input
        # ----------------------------
        file = request.files.get('image')
        model_choice = request.form.get('model_choice', 'Engine S')

        if not file:
            return jsonify({"status": "error", "message": "No image uploaded"}), 400

        # Read raw bytes to preserve original image
        raw_data = file.read()

        # ----------------------------
        # Step 1: Save Original Image
        # ----------------------------
        filename = secure_filename(f"{int(time.time())}_{file.filename}")
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        with open(file_path, "wb") as f:
            f.write(raw_data)

        # ----------------------------
        # Step 2: Preprocess Image for Model
        # ----------------------------
        model_name = "vegetable_101" if model_choice == "Engine X" else "vegetable_23"
        render_url = f"{BASE_URL}/v1/models/{model_name}:predict"
        target_size = 101 if model_name == "vegetable_101" else 23

        # Convert to grayscale and resize
        img = Image.open(io.BytesIO(raw_data)).convert("L")
        img_resized = img.resize((target_size, target_size))
        img_array = np.array(img_resized).reshape((1, target_size, target_size, 1)).astype("float32")

        # ----------------------------
        # Step 3: Model Inference
        # ----------------------------
        payload = {"instances": img_array.tolist()}
        start_time = time.time()
        response = requests.post(render_url, json=payload, timeout=20)
        latency_ms = int((time.time() - start_time) * 1000)

        if response.status_code != 200:
            return jsonify({"status": "error", "message": "Model server error"}), 500

        # Extract prediction
        predictions = response.json()["predictions"][0]
        class_idx = int(np.argmax(predictions))
        result_label = CLASSES[class_idx].replace('_', ' ')
        confidence = float(predictions[class_idx])

        # ----------------------------
        # Step 4: Store Prediction in DB
        # ----------------------------
        new_record = Prediction(
            user_id=session.get('user_id'),      # Link to authenticated user
            label=result_label,
            confidence=confidence,
            model_used=model_choice,
            image_filename=filename,             # Original saved image
            inference_time=latency_ms
        )
        
        db.session.add(new_record)
        db.session.commit()

        logger.info(f"Stored prediction: {result_label} via {model_choice}")

        # ----------------------------
        # Step 5: Return Response
        # ----------------------------
        return jsonify({
            "status": "success",
            "label": result_label,
            "confidence": confidence,
            "model_used": model_choice,
            "latency": latency_ms
        })

    except Exception as e:
        # Rollback DB transaction if anything fails
        db.session.rollback()
        logger.exception("Prediction failure")
        return jsonify({"status": "error", "message": str(e)}), 500


@api_bp.route('/predict', methods=['GET'])
def predict_page():
    """
    Display prediction history for the logged-in user.
    Renders a table of previous predictions.
    """
    user_id = session.get('user_id')
    records = []

    if user_id:
        # Query user-specific prediction history, newest first
        records = Prediction.query.filter_by(user_id=user_id).order_by(Prediction.timestamp.desc()).all()
    
    return render_template('predict.html', records=records)
