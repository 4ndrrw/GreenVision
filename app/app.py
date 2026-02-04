import os
from flask import Flask, render_template

def create_app():
    app = Flask(__name__)
    app.secret_key = os.urandom(24)

    @app.route('/')
    def home():
        return render_template('home.html')

    @app.route('/login')
    def login():
        return render_template('login.html')

    return app