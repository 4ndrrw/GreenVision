import pytest
from app.app import create_app
from app.utils.database import db
from app.models.user import User


# -------------------------------------------------
# Pytest Fixture: Flask Test Client with In-Memory DB
# -------------------------------------------------

@pytest.fixture
def client():
    """
    Creates a Flask test client using an in-memory SQLite database.
    Ensures DB is setup and torn down for isolation between tests.
    """
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'
    })

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.session.remove()
            db.drop_all()


# -------------------------------------------------
# Registration Tests
# -------------------------------------------------

def test_register_success(client):
    """
    Successful registration:
    - Valid input accepted
    - Success message flashed
    - User persisted in DB
    """
    response = client.post('/register', data={
        'username': 'newuser',
        'password': 'password123'
    }, follow_redirects=True)
    
    assert b"Account created!" in response.data

    with client.application.app_context():
        assert User.find_by_username('newuser') is not None


def test_register_duplicate(client):
    """
    Duplicate username is rejected:
    - Triggers `if User.find_by_username(...)` branch
    """
    with client.application.app_context():
        User.create('existinguser', 'pass123')
    
    response = client.post('/register', data={
        'username': 'existinguser',
        'password': 'newpassword'
    }, follow_redirects=True)

    assert b"Username already exists." in response.data


def test_register_empty_fields(client):
    """
    Registration fails with empty username or password:
    - Triggers `if not username or not password` branch
    """
    response = client.post('/register', data={'username':'', 'password':''}, follow_redirects=True)
    assert b"Please fill out all fields." in response.data


def test_register_page_get(client):
    """GET /register should return 200."""
    response = client.get('/register')
    assert response.status_code == 200


# -------------------------------------------------
# API Username Check Tests
# -------------------------------------------------

def test_api_username_available_and_taken(client):
    """
    /api/check_username endpoint:
    - Returns False for available username
    - Returns True for taken username
    """
    # Available username
    res1 = client.get('/api/check_username?username=available')
    assert res1.get_json()['exists'] is False

    # Taken username
    with client.application.app_context():
        User.create('taken', 'pass123')

    res2 = client.get('/api/check_username?username=taken')
    assert res2.get_json()['exists'] is True


def test_api_username_empty_query(client):
    """
    Empty query should return False:
    - Triggers `if not username` branch
    """
    res = client.get('/api/check_username?username=')
    assert res.get_json()['exists'] is False


# -------------------------------------------------
# Login Tests
# -------------------------------------------------

def test_login_success(client):
    """
    Successful login:
    - Correct credentials authenticate user
    - Success message flashed
    - Session established
    """
    with client.application.app_context():
        User.create('testuser', 'secret')

    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'secret'
    }, follow_redirects=True)
    
    assert b"Welcome back" in response.data


def test_login_wrong_password(client):
    """Login fails if password is incorrect."""
    with client.application.app_context():
        User.create('testuser', 'secret')

    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'wrongpassword'
    }, follow_redirects=True)
    
    assert b"Incorrect password." in response.data


def test_login_nonexistent_user(client):
    """Login fails if user does not exist."""
    response = client.post('/login', data={
        'username': 'ghost',
        'password': 'pass'
    }, follow_redirects=True)
    
    assert b"Username does not exist." in response.data


def test_login_empty_username(client):
    """Login fails if username field is empty."""
    response = client.post('/login', data={
        'username': '',
        'password': 'pass'
    }, follow_redirects=True)
    
    assert b"Please enter your username." in response.data


def test_login_empty_password(client):
    """Login fails if password field is empty."""
    response = client.post('/login', data={
        'username': 'testuser',
        'password': ''
    }, follow_redirects=True)
    
    assert b"Please enter your password." in response.data


def test_login_page_get(client):
    """GET /login should return 200."""
    response = client.get('/login')
    assert response.status_code == 200


# -------------------------------------------------
# Logout Test
# -------------------------------------------------

def test_logout(client):
    """
    Logout functionality:
    - Session cleared
    - Redirected to login page
    - Flash message displayed
    """
    response = client.get('/logout', follow_redirects=True)
    assert b"You have been logged out safely." in response.data


# -------------------------------------------------
# User Model Tests
# -------------------------------------------------

def test_user_repr():
    """User model __repr__ returns expected string."""
    user = User(username="CoverageBot")
    assert repr(user) == "<User CoverageBot>"
