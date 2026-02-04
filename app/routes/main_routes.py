from flask import Blueprint, render_template

# Define the blueprint for general navigation
main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    """
    Renders the landing page for GreenVision AI.
    Provides users with an overview of the vegetable classification tool.
    """
    return render_template('home.html', title="Home | GreenVision AI")

@main_bp.route('/login')
def login():
    """
    Renders the secure login interface.
    Allows existing users to access their prediction history.
    """
    return render_template('login.html', title="Login | GreenVision AI")

@main_bp.route('/register')
def register():
    """
    Renders the new account creation page.
    Equipped with live validation for a seamless onboarding experience.
    """
    return render_template('register.html', title="Register | GreenVision AI")