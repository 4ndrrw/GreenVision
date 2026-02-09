from app.utils.database import db
from datetime import datetime, timezone # Import timezone

class Prediction(db.Model):
    __tablename__ = 'prediction'

    id = db.Column(db.Integer, primary_key=True)
    # Link the prediction to a specific user for secure history retrieval
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    
    label = db.Column(db.String(100), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    model_used = db.Column(db.String(50), nullable=False)
    image_filename = db.Column(db.String(255), nullable=False)
    
    # Updated to resolve DeprecationWarning
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    inference_time = db.Column(db.Integer, nullable=True)

    # Relationship to easily access user data if needed
    user = db.relationship('User', backref=db.backref('predictions', lazy=True))