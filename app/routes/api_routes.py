import time
import requests
import numpy as np
from PIL import Image
import io
import logging
from flask import Blueprint, request, jsonify, current_app
from app.utils.database import db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__)

# 1. Define the class list matching your working example
CLASSES = [
    'Bean', 'Bitter_Gourd', 'Bottle_Gourd and Cucumber', 'Brinjal', 
    'Broccoli and Cauliflower', 'Cabbage', 'Capsicum', 
    'Carrot and Radish', 'Potato', 'Pumpkin', 'Tomato'
]

# 2. Configuration
MODEL_NAME = "vegetable_101" 
BASE_URL = "https://ca2-daaa2b04-2423708-andrewpang.onrender.com"
RENDER_URL = f"{BASE_URL}/v1/models/{MODEL_NAME}:predict"

@api_bp.route('/predict', methods=['POST'])
def predict():
    try:
        file = request.files.get('image')
        model_choice = request.form.get('model_choice', 'Engine S')

        if not file:
            logger.error("Prediction failed: No image in request")
            return jsonify({"status": "error", "message": "No image uploaded"}), 400

        # Map Engine → Actual Model Name
        if model_choice == "Engine X":
            model_name = "vegetable_101"
        else:
            model_name = "vegetable_23"

        render_url = f"{BASE_URL}/v1/models/{model_name}:predict"
        target_size = 101 if model_name == "vegetable_101" else 23

        logger.info(f"Using model: {model_name} (Engine: {model_choice})")

        # Preprocess Image (same for both engines)
        raw_data = file.read()
        img = Image.open(io.BytesIO(raw_data)).convert("L")  # grayscale
        img_resized = img.resize((target_size, target_size))
        img_array = np.array(img_resized).reshape(
            (1, target_size, target_size, 1)
        ).astype("float32")

        payload = {"instances": img_array.tolist()}

        # Send request to model server
        start_time = time.time()
        response = requests.post(render_url, json=payload, timeout=20)
        latency_ms = int((time.time() - start_time) * 1000)

        if response.status_code != 200:
            logger.error(f"Render Error {response.status_code}: {response.text}")
            return jsonify({"status": "error", "message": "Model server error"}), 500

        predictions = response.json()["predictions"][0]

        # Final prediction
        class_idx = int(np.argmax(predictions))
        result_label = CLASSES[class_idx]
        confidence = float(predictions[class_idx])

        logger.info(f"FINAL: {result_label} ({confidence*100:.2f}%)")

        # Return response
        return jsonify({
            "status": "success",
            "label": result_label,
            "confidence": confidence,
            "model_used": model_choice,
            "latency": latency_ms
        })

    except Exception as e:
        logger.exception("Prediction failure")
        return jsonify({"status": "error", "message": str(e)}), 500