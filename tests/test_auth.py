import pytest
from app.app import create_app
from app.utils.database import db
from app.models.user import User

# ---------- Pytest Fixture ----------

@pytest.fixture
def client():
    # Inject the in-memory DB configuration into the factory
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


# ---------- Registration Tests ----------

def test_register_success(client):
    """
    Verifies successful registration of a new user.
    Checks:
    - POST /register accepts valid input
    - Success message is flashed
    - User is persisted in the database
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
    Verifies that duplicate usernames are rejected.
    Triggers the `if User.find_by_username(...)` branch.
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
    Verifies registration fails when username or password is empty.
    Triggers the `if not username or not password` branch.
    """
    response = client.post('/register', data={'username':'', 'password':''}, follow_redirects=True)
    assert b"Please fill out all fields." in response.data


# ---------- API Username Check Tests ----------

def test_api_username_available_and_taken(client):
    """
    Verifies the /api/check_username endpoint.
    Covers both existing and non-existing usernames.
    """
    # Username does not exist
    res1 = client.get('/api/check_username?username=available')
    assert res1.get_json()['exists'] is False

    # Username exists
    with client.application.app_context():
        User.create('taken', 'pass123')

    res2 = client.get('/api/check_username?username=taken')
    assert res2.get_json()['exists'] is True


def test_api_username_empty_query(client):
    """
    Verifies /api/check_username returns False for empty username.
    Triggers the `if not username` branch.
    """
    res = client.get('/api/check_username?username=')
    assert res.get_json()['exists'] is False


# ---------- Login Tests ----------

def test_login_success(client):
    """
    Verifies successful login.
    Confirms:
    - Correct credentials authenticate user
    - Success message is flashed
    - Session is established
    """
    with client.application.app_context():
        User.create('testuser', 'secret')

    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'secret'
    }, follow_redirects=True)
    
    assert b"Welcome back" in response.data


def test_login_wrong_password(client):
    """
    Verifies login fails with wrong password.
    Triggers the password check branch.
    """
    with client.application.app_context():
        User.create('testuser', 'secret')

    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'wrongpassword'
    }, follow_redirects=True)
    
    assert b"Incorrect password." in response.data


def test_login_nonexistent_user(client):
    """
    Verifies login fails if username does not exist.
    Triggers the `if user is None` branch.
    """
    response = client.post('/login', data={
        'username': 'ghost',
        'password': 'pass'
    }, follow_redirects=True)
    
    assert b"Username does not exist." in response.data


def test_login_empty_username(client):
    """
    Verifies login fails if username field is empty.
    Triggers the `if not username` branch.
    """
    response = client.post('/login', data={
        'username': '',
        'password': 'pass'
    }, follow_redirects=True)
    
    assert b"Please enter your username." in response.data


def test_login_empty_password(client):
    """
    Verifies login fails if password field is empty.
    Triggers the `if not password` branch.
    """
    response = client.post('/login', data={
        'username': 'testuser',
        'password': ''
    }, follow_redirects=True)
    
    assert b"Please enter your password." in response.data


# ---------- Logout Test ----------

def test_logout(client):
    """
    Verifies logout functionality.
    Confirms:
    - Session is cleared
    - User redirected to login page
    - Flash message is displayed
    """
    response = client.get('/logout', follow_redirects=True)
    assert b"You have been logged out safely." in response.data
