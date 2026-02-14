import os
from flask import Flask
from app.utils.database import db
from app.routes.main_routes import main_bp
from app.routes.auth_routes import auth_bp
from app.routes.api_routes import api_bp 

def create_app(test_config=None):
    app = Flask(__name__, template_folder='templates', static_folder='static')
    # FIXED: Use a static key for dev so sessions persist across reloads
    app.secret_key = 'dev-secret-key-greenvision-ai'

    # Base configuration
    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, '..', 'instance', 'greenvision.db')
    
    # 2. Define Upload Configuration
    # This is essential for saving the photos users upload for classification
    UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads')
    
    app.config.update(
        SQLALCHEMY_DATABASE_URI='sqlite:///' + db_path,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=UPLOAD_FOLDER,
        MAX_CONTENT_LENGTH=16 * 1024 * 1024  # Limit uploads to 16MB
    )

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    
    # Register Blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    # 3. Register the API blueprint with a URL prefix
    app.register_blueprint(api_bp, url_prefix='/api')

    with app.app_context():
        # Ensure instance and upload folders exist
        instance_path = os.path.join(basedir, '..', 'instance')
        for path in [instance_path, UPLOAD_FOLDER]:
            if not os.path.exists(path):
                os.makedirs(path)
        
        # 4. Import all models before create_all()
        # Ensure you include your new Prediction/History model here!
        from app.models.user import User
        from app.models.prediction import Prediction
        # from app.models.prediction import Prediction  # Example name
        db.create_all()

    return app