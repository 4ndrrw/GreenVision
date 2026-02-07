from flask import Blueprint, render_template

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    """Renders the central landing page."""
    return render_template('home.html', title="Home | GreenVision AI")

@main_bp.route('/predict')
def predict():
    """Renders the prediction page."""
    return render_template('predict.html', title="Predict | GreenVision AI")