import os
from flask import Flask
from app.utils.database import db
from app.routes.main_routes import main_bp
from app.routes.auth_routes import auth_bp

def create_app():
    # Initialize the Flask application
    app = Flask(__name__, 
                template_folder='templates', 
                static_folder='static')

    # Security and Database Configuration
    app.secret_key = os.urandom(24)
    
    # Setting the SQLite database path inside the 'instance' folder
    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, '..', 'instance', 'greenvision.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Initialize the database with the app
    db.init_app(app)

    # Register Blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)

    # Automatically create database tables
    with app.app_context():
        # Ensure the instance folder exists
        instance_path = os.path.join(basedir, '..', 'instance')
        if not os.path.exists(instance_path):
            os.makedirs(instance_path)
            
        # Import models here to ensure they are registered with SQLAlchemy
        from app.models.user import User
        db.create_all()

    return app