from flask import Blueprint, render_template

# Define the blueprint for general navigation
main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    """Renders the landing page for GreenVision AI."""
    return render_template('home.html', title="Home | GreenVision AI")

@main_bp.route('/login')
def login():
    """Renders the Emerald-themed login page."""
    return render_template('login.html', title="Login | GreenVision AI")