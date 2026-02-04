import os
from flask import Flask
from app.utils.database import db
from app.routes.main_routes import main_bp
from app.routes.auth_routes import auth_bp

def create_app(test_config=None):
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.secret_key = os.urandom(24)

    # Base configuration
    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, '..', 'instance', 'greenvision.db')
    
    app.config.update(
        SQLALCHEMY_DATABASE_URI='sqlite:///' + db_path,
        SQLALCHEMY_TRACK_MODIFICATIONS=False
    )

    # Overwrite with test_config (like :memory:) if provided
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)

    with app.app_context():
        instance_path = os.path.join(basedir, '..', 'instance')
        if not os.path.exists(instance_path):
            os.makedirs(instance_path)
        from app.models.user import User
        db.create_all()

    return app