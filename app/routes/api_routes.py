import requests
import base64
from flask import Blueprint, request, jsonify, current_app

api_bp = Blueprint('api', __name__)

# Your specific API configuration
MODEL_NAME = "vegetable_101"
BASE_URL = "https://ca2-daaa2b04-2423708-andrewpang.onrender.com"
RENDER_URL = f"{BASE_URL}/v1/models/{MODEL_NAME}:predict"

@api_bp.route('/predict', methods=['POST'])
def predict():
    try:
        # 1. Get the image from the frontend upload
        if 'image' not in request.files:
            return jsonify({"status": "error", "message": "No image provided"}), 400
        
        file = request.files['image']
        
        # 2. Convert image to Base64 (Standard for TensorFlow Serving APIs)
        image_content = file.read()
        image_base64 = base64.b64encode(image_content).decode('utf-8')

        # 3. Prepare the payload for your Render model
        # Note: The 'instances' key is the standard requirement for TF Serving
        payload = {
            "instances": [
                {"b64": image_base64}
            ]
        }

        # 4. Send the request to Render
        response = requests.post(RENDER_URL, json=payload)
        response.raise_for_status() # Raise error if Render returns 4xx or 5xx
        
        prediction_data = response.json()

        # 5. Extract the label and confidence (Adjust keys based on your specific model output)
        # Example: assuming output is [ [0.1, 0.8, 0.1] ]
        predictions = prediction_data.get('predictions', [[]])[0]
        
        # Mapping (Ensure this list matches your model's training classes!)
        classes = ['Broccoli', 'Capsicum', 'Tomato', 'Spinach', 'Kale', 'Carrot'] 
        max_idx = predictions.index(max(predictions))
        
        return jsonify({
            "status": "success",
            "label": classes[max_idx],
            "confidence": float(max(predictions)),
            "raw_output": predictions
        })

    except requests.exceptions.RequestException as e:
        return jsonify({"status": "error", "message": f"Model Server Error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500