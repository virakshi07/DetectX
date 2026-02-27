import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_create_complaint():
    response = client.post("/complaints", json={
        "image_url": "road.jpg",
        "latitude": 19.076,
        "longitude": 72.877
    })
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["status"] == "reported"