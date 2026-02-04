import pytest
from app.app import create_app
from app.utils.database import db
from app.models.user import User

# ---------- Pytest Fixture ----------

@pytest.fixture
def client():
    """
    Creates a fresh Flask test client backed by an in-memory database.

    Purpose:
    - Ensures test isolation
    - Prevents pollution of the real database
    - Guarantees predictable test results
    """
    app = create_app()
    app.config['TESTING'] = True

    # Use temporary in-memory SQLite DB for fast, clean tests
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.test_client() as client:
        # Push app context so database operations are allowed
        with app.app_context():
            db.create_all()

        yield client


# ---------- Signup Tests ----------

def test_signup_success(client):
    """
    Verifies that a new user can successfully sign up.

    This test confirms:
    - POST /signup accepts valid input
    - Success feedback is shown to the user
    - User record is actually persisted in the database
    """
    response = client.post('/signup', data={
        'username': 'newuser',
        'password': 'password123'
    }, follow_redirects=True)

    # Confirms success message is rendered
    assert b"Account created!" in response.data

    # Confirms the user was saved to the database
    with client.application.app_context():
        assert User.find_by_username('newuser') is not None


def test_signup_duplicate(client):
    """
    Verifies that duplicate usernames are rejected.

    This test explicitly triggers:
    - The `if User.find_by_username(...)` validation branch
    - Proper error feedback when username already exists
    """
    # Pre-create a user to simulate an existing account
    with client.application.app_context():
        User.create('existinguser', 'pass123')
    
    response = client.post('/signup', data={
        'username': 'existinguser',
        'password': 'newpassword'
    }, follow_redirects=True)

    # Confirms duplicate username error message
    assert b"Username already exists." in response.data


# ---------- API Endpoint Tests ----------

def test_api_username_check(client):
    """
    Tests the username availability API endpoint.

    Verifies:
    - Non-existent usernames return exists=False
    - Existing usernames return exists=True
    """
    # Case 1: Username does not exist
    res1 = client.get('/api/check_username?username=available')
    assert res1.get_json()['exists'] is False
    
    # Case 2: Username exists
    with client.application.app_context():
        User.create('taken', 'pass123')

    res2 = client.get('/api/check_username?username=taken')
    assert res2.get_json()['exists'] is True


# ---------- Login Tests ----------

def test_login_success(client):
    """
    Verifies successful login with correct credentials.

    Confirms:
    - Authentication logic works
    - User is redirected to the expected page
    - Success feedback is displayed
    """
    with client.application.app_context():
        User.create('testuser', 'secret')
    
    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'secret'
    }, follow_redirects=True)

    # Confirms successful login feedback
    assert b"Welcome back" in response.data


def test_login_wrong_password(client):
    """
    Verifies login failure when an incorrect password is used.

    This test covers:
    - Password verification logic
    - Error messaging for failed authentication
    """
    with client.application.app_context():
        User.create('testuser', 'secret')
    
    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'wrongpassword'
    }, follow_redirects=True)

    # Confirms incorrect password message
    assert b"Incorrect password." in response.data


# ---------- Logout Test ----------

def test_logout(client):
    """
    Verifies that the logout route works correctly.

    Confirms:
    - Logout endpoint is accessible
    - User is redirected after logout
    - Logout confirmation message is displayed
    """
    response = client.get('/logout', follow_redirects=True)

    # Confirms logout success feedback
    assert b"You have been logged out safely." in response.data
