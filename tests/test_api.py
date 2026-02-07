import pytest
import io
from PIL import Image
from unittest.mock import patch, MagicMock
from app.app import create_app
from app.utils.database import db

@pytest.fixture
def app():
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})
    with app.app_context():
        db.create_all()
        yield app

@pytest.fixture
def client(app):
    return app.test_client()

# Helper function to create a valid image in memory
def create_test_image():
    file = io.BytesIO()
    # Create a simple 1x1 grayscale image
    image = Image.new('L', (1, 1))
    image.save(file, 'jpeg')
    file.name = 'test.jpg'
    file.seek(0)
    return file

def test_predict_no_image(client):
    response = client.post('/api/predict')
    assert response.status_code == 400
    assert response.json['status'] == 'error'
    assert "No image uploaded" in response.json['message']

@patch('requests.post')
def test_predict_success(mock_post, client):
    # 1. Mock the Render API response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "predictions": [[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.9, 0.0, 0.1]] # Potato at index 8
    }
    mock_post.return_value = mock_response

    # 2. Use the helper to create a REAL image buffer
    data = {
        'image': (create_test_image(), 'test.jpg')
    }

    response = client.post('/api/predict', data=data, content_type='multipart/form-data')

    assert response.status_code == 200
    assert response.json['label'] == 'Potato'
    # Confidence is 0.9 in our mock above
    assert response.json['confidence'] == 0.9

@patch('requests.post')
def test_predict_server_error(mock_post, client):
    """Test behavior when the Render model server returns an error."""
    mock_response = MagicMock()
    mock_response.status_code = 500
    mock_response.text = "Internal Server Error"
    mock_post.return_value = mock_response

    data = {
        'image': (create_test_image(), 'test.jpg')
    }

    response = client.post('/api/predict', data=data, content_type='multipart/form-data')
    
    assert response.status_code == 500
    # Matches the generic error message returned in your api_routes.py try/except
    assert "Model server error" in response.json['message']