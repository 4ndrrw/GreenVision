import pytest
from app.app import create_app
from app.utils.database import db

# ---------- Pytest Fixtures ----------

@pytest.fixture
def client():
    """
    Creates a fresh Flask test client for each test case.

    Key goals:
    - Isolate tests from one another
    - Avoid touching the production database
    - Ensure predictable, repeatable test outcomes
    """
    app = create_app()

    # Enable Flask testing mode:
    # - Better error reporting
    # - Disables error catching during request handling
    app.config['TESTING'] = True

    # Use an in-memory SQLite database:
    # - Extremely fast
    # - Automatically wiped after each test session
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    # Creates a test client that can simulate HTTP requests
    with app.test_client() as client:
        # Push application context so Flask extensions (e.g. SQLAlchemy) work
        with app.app_context():
            # Create all database tables defined by models
            db.create_all()

        # Yield the client to the test functions
        yield client


# ---------- Route Rendering Tests ----------

def test_login_page_renders(client):
    """
    Ensures the login page is reachable and renders successfully.

    This test verifies:
    - The /login route exists
    - The page loads without server errors
    - Core UI text is present (basic smoke test)
    """
    response = client.get('/login')

    # HTTP 200 confirms the route handled the request successfully
    assert response.status_code == 200

    # Verifies branding and primary CTA text exists in the rendered HTML
    assert b"Welcome Back" in response.data
    assert b"Sign in" in response.data


def test_register_page_renders(client):
    """
    Ensures the registration page loads correctly.

    Why this test matters:
    - Increases overall test coverage
    - Confirms the registration flow entry point is not broken
    - Catches template or routing errors early
    """
    response = client.get('/register')

    # Page should load successfully
    assert response.status_code == 200

    # Confirms expected registration-specific UI text is present
    assert b"Join GreenVision" in response.data
    assert b"Create Account" in response.data
