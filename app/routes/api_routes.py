import os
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
        if not file:
            logger.error("Prediction failed: No image in request")
            return jsonify({"status": "error", "message": "No image uploaded"}), 400

        # Determine target size based on model name
        target_size = 23 if "vegetable_23" in MODEL_NAME else 101
        logger.info(f"Processing file: {file.filename} for model: {MODEL_NAME} (Size: {target_size})")

        # 3. Dynamic Preprocessing (Matching Example Script)
        raw_data = file.read()
        img = Image.open(io.BytesIO(raw_data)).convert("L")
        img_resized = img.resize((target_size, target_size))

        # CONVERT TO ARRAY: Note - Division by 255.0 is removed to match example
        # Reshape into (1, H, W, 1) and convert to float32
        img_array = np.array(img_resized).reshape((1, target_size, target_size, 1)).astype("float32")
        
        # --- DEBUG: Value Verification ---
        logger.info(f"Pixel Range: min={np.min(img_array)}, max={np.max(img_array)}")

        # 4. Prepare JSON Payload
        payload = {"instances": img_array.tolist()}

        # 5. Request Prediction from Cloud Service
        logger.info(f"Sending request to: {RENDER_URL}")
        response = requests.post(RENDER_URL, json=payload, timeout=20)
        
        if response.status_code != 200:
            logger.error(f"Render Error {response.status_code}: {response.text}")
            return jsonify({"status": "error", "message": "Model server error"}), 500

        response_data = response.json()
        predictions = response_data["predictions"][0]
        
        # --- DEBUG: Probability Breakdown ---
        logger.info("--- Prediction Distribution ---")
        for i, prob in enumerate(predictions):
            if prob > 0.001: # Only log significant probabilities
                logger.info(f"{CLASSES[i]}: {prob*100:.2f}%")
        
        class_idx = np.argmax(predictions)
        result_label = CLASSES[class_idx]
        confidence = float(predictions[class_idx])

        logger.info(f"FINAL PREDICTION: {result_label} ({confidence*100:.1f}%)")
        
        return jsonify({
            "status": "success",
            "label": result_label,
            "confidence": confidence
        })

    except Exception as e:
        logger.exception("An unexpected error occurred during prediction")
        return jsonify({"status": "error", "message": str(e)}), 500