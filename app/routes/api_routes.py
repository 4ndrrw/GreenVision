import os
import requests
import numpy as np
from PIL import Image
import io
from flask import Blueprint, request, jsonify, current_app
from app.utils.database import db
# Ensure you import your Prediction model here to save to the database

api_bp = Blueprint('api', __name__)

# Configuration matching your example
CLASSES = [
    'Bean', 'Bitter_Gourd', 'Bottle_Gourd and Cucumber', 'Brinjal', 
    'Broccoli and Cauliflower', 'Cabbage', 'Capsicum', 
    'Carrot and Radish', 'Potato', 'Pumpkin', 'Tomato'
]
MODEL_NAME = "vegetable_101"
BASE_URL = "https://ca2-daaa2b04-2423708-andrewpang.onrender.com"
RENDER_URL = f"{BASE_URL}/v1/models/{MODEL_NAME}:predict"

@api_bp.route('/predict', methods=['POST'])
def predict():
    try:
        file = request.files.get('image')
        if not file:
            return jsonify({"status": "error", "message": "No image uploaded"}), 400

        # 1. Preprocessing (Grayscale + Resize to 101x101)
        # We use BytesIO to read the file in memory without saving yet
        img = Image.open(io.BytesIO(file.read())).convert("L")
        img_resized = img.resize((101, 101))
        
        # 2. Convert to Normalized Numpy Array
        img_array = np.array(img_resized).astype("float32") / 255.0
        
        # 3. Reshape to (1, 101, 101, 1) for the model input
        img_array = img_array.reshape((1, 101, 101, 1))

        # 4. Prepare JSON Payload
        payload = {"instances": img_array.tolist()}

        # 5. Send to Render
        response = requests.post(RENDER_URL, json=payload, timeout=20)
        response.raise_for_status()
        
        predictions = response.json()["predictions"][0]
        class_idx = np.argmax(predictions)
        
        result_label = CLASSES[class_idx]
        confidence = float(predictions[class_idx])

        # Optional: Save image and record to DB here before returning
        
        return jsonify({
            "status": "success",
            "label": result_label,
            "confidence": confidence
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500