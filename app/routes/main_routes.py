from flask import Blueprint, render_template, session
from app.models.prediction import Prediction
from app.utils.database import db

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    """Renders the central landing page."""
    return render_template('home.html', title="Home | GreenVision AI")

@main_bp.route('/predict')
def predict():
    """Renders the prediction page with historical records."""
    user_id = session.get("user_id")
    records = []
    
    # Requirement 6 & 7: Fetch history if user is logged in
    if user_id:
        records = Prediction.query.filter_by(user_id=user_id).order_by(Prediction.timestamp.desc()).all()
    
    return render_template('predict.html', title="Predict | GreenVision AI", records=records)

@main_bp.route("/clear_history", methods=["POST"])
def clear_history():
    user_id = session.get("user_id")
    if not user_id:
        return {"error": "Not logged in"}, 401

    # Delete all predictions for the current user
    Prediction.query.filter_by(user_id=user_id).delete()
    db.session.commit()

    return {"status": "success"}, 204  # No content