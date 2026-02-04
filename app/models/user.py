from app.utils.database import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash

class User(db.Model, UserMixin):
    """
    Represents a user in the GreenVision system.
    Handles data persistence and credential verification.
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    @staticmethod
    def create(username, password):
        """
        Hashes the password and saves a new user to the database.
        """
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, password=hashed_password)
        
        db.session.add(new_user)
        db.session.commit()
        return new_user

    @staticmethod
    def find_by_username(username):
        """
        Retrieves a user record by their unique username.
        Returns None if no user is found.
        """
        return User.query.filter_by(username=username).first()

    def __repr__(self):
        return f'<User {self.username}>'