import pytest
import io
from PIL import Image
from unittest.mock import patch, MagicMock
from app.app import create_app
from app.utils.database import db


# -------------------------------------------------
# Test App Setup (In-Memory SQLite for isolation)
# -------------------------------------------------

@pytest.fixture
def app():
    """Create a test app with an in-memory database."""
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'
    })

    with app.app_context():
        db.create_all()
        yield app


@pytest.fixture
def client(app):
    """Flask test client."""
    return app.test_client()


# -------------------------------------------------
# Helper Utilities
# -------------------------------------------------

def create_test_image():
    """Generate a minimal in-memory JPEG image for upload testing."""
    file = io.BytesIO()
    image = Image.new('L', (1, 1))  # 1x1 grayscale image
    image.save(file, 'jpeg')
    file.name = 'test.jpg'
    file.seek(0)
    return file


# -------------------------------------------------
# API Tests
# -------------------------------------------------

def test_predict_no_image(client):
    """POST without image should return 400."""
    response = client.post('/api/predict')
    assert response.status_code == 400


@patch('requests.post')
def test_predict_success(mock_post, client):
    """Successful prediction flow for both model engines."""

    # Mock external Render API response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "predictions": [
            [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.9, 0.0, 0.1]  # Potato
        ]
    }
    mock_post.return_value = mock_response

    # ---- Engine S ----
    data_s = {
        'image': (create_test_image(), 'test.jpg'),
        'model_choice': 'Engine S'
    }

    res = client.post(
        '/api/predict',
        data=data_s,
        content_type='multipart/form-data'
    )

    assert res.status_code == 200
    assert res.json['label'] == 'Potato'

    # ---- Engine X (fresh image to avoid closed file error) ----
    data_x = {
        'image': (create_test_image(), 'test.jpg'),
        'model_choice': 'Engine X'
    }

    res2 = client.post(
        '/api/predict',
        data=data_x,
        content_type='multipart/form-data'
    )

    assert res2.status_code == 200


@patch('requests.post')
def test_predict_server_error(mock_post, client):
    """External API returns 500 → endpoint should return 500."""

    mock_response = MagicMock()
    mock_response.status_code = 500
    mock_post.return_value = mock_response

    data = {'image': (create_test_image(), 'test.jpg')}

    response = client.post(
        '/api/predict',
        data=data,
        content_type='multipart/form-data'
    )

    assert response.status_code == 500


@patch('requests.post')
@patch('app.utils.database.db.session.add')
def test_predict_database_error(mock_add, mock_post, client):
    """
    Force database failure to trigger rollback/exception branch
    for full coverage.
    """

    # Mock successful API response
    mock_post.return_value = MagicMock(
        status_code=200,
        json=lambda: {"predictions": [[0.9] + [0.0] * 10]}
    )

    # Simulate DB failure
    mock_add.side_effect = Exception("DB Fail")

    data = {'image': (create_test_image(), 'test.jpg')}

    response = client.post(
        '/api/predict',
        data=data,
        content_type='multipart/form-data'
    )

    assert response.status_code == 500
    assert "DB Fail" in response.json['message']


def test_predict_page_get(client):
    """Test GET route behavior for anonymous and logged-in users."""

    # Anonymous user
    res1 = client.get('/api/predict')
    assert res1.status_code == 200

    # Simulate logged-in user
    with client.session_transaction() as sess:
        sess['user_id'] = 1

    res2 = client.get('/api/predict')
    assert res2.status_code == 200
