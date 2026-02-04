import pytest
from app.app import create_app

@pytest.fixture
def client():
    """Configures the app for testing using the CA1-style factory."""
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_login_page_loads(client):
    """Checks if the login page renders successfully with 200 OK."""
    response = client.get('/login')
    assert response.status_code == 200
    # Verifying specific GreenVision content
    assert b"Welcome Back" in response.data
    assert b"Sign in" in response.data