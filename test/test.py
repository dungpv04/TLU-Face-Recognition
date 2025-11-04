import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from face_recoginze_api.app import app
from face_recoginze_api.database.database import get_session
from face_recoginze_api.models.models import FaceTemplate

# Create test database
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session

@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()

def test_create_face_template(client: TestClient):
    """Test creating a face template"""
    face_template_data = {
        "student_id": 1,
        "image_path": "/test/path/image.jpg",
        "face_encoding": [0.1, 0.2, 0.3] * 170,  # 512 dimensions
        "is_primary": True
    }
    
    response = client.post("/api/v1/face-templates/", json=face_template_data)
    assert response.status_code == 200
    data = response.json()
    assert data["student_id"] == 1
    assert data["image_path"] == "/test/path/image.jpg"
    assert data["is_primary"] == True

def test_get_face_template(client: TestClient):
    """Test getting a face template by ID"""
    # First create a face template
    face_template_data = {
        "student_id": 2,
        "image_path": "/test/path/image2.jpg",
        "face_encoding": [0.1, 0.2, 0.3] * 170,
        "is_primary": False
    }
    
    create_response = client.post("/api/v1/face-templates/", json=face_template_data)
    created_template = create_response.json()
    
    # Get the face template
    response = client.get(f"/api/v1/face-templates/{created_template['id']}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == created_template["id"]
    assert data["student_id"] == 2

def test_get_face_templates_by_student(client: TestClient):
    """Test getting all face templates for a student"""
    student_id = 3
    
    # Create multiple face templates for the same student
    for i in range(2):
        face_template_data = {
            "student_id": student_id,
            "image_path": f"/test/path/image{i}.jpg",
            "face_encoding": [0.1 + i, 0.2 + i, 0.3 + i] * 170,
            "is_primary": i == 0
        }
        client.post("/api/v1/face-templates/", json=face_template_data)
    
    # Get all templates for the student
    response = client.get(f"/api/v1/face-templates/student/{student_id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(template["student_id"] == student_id for template in data)

def test_update_face_template(client: TestClient):
    """Test updating a face template"""
    # Create a face template
    face_template_data = {
        "student_id": 4,
        "image_path": "/test/path/original.jpg",
        "is_primary": False
    }
    
    create_response = client.post("/api/v1/face-templates/", json=face_template_data)
    created_template = create_response.json()
    
    # Update the face template
    update_data = {
        "image_path": "/test/path/updated.jpg",
        "is_primary": True
    }
    
    response = client.put(f"/api/v1/face-templates/{created_template['id']}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["image_path"] == "/test/path/updated.jpg"
    assert data["is_primary"] == True

def test_delete_face_template(client: TestClient):
    """Test deleting a face template"""
    # Create a face template
    face_template_data = {
        "student_id": 5,
        "image_path": "/test/path/to_delete.jpg"
    }
    
    create_response = client.post("/api/v1/face-templates/", json=face_template_data)
    created_template = create_response.json()
    
    # Delete the face template
    response = client.delete(f"/api/v1/face-templates/{created_template['id']}")
    assert response.status_code == 200
    
    # Verify it's deleted
    get_response = client.get(f"/api/v1/face-templates/{created_template['id']}")
    assert get_response.status_code == 404

def test_health_check(client: TestClient):
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
