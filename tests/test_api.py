from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def login(username, password):
    response = client.post("/auth/login",
        json={
            "username": username,
            "password": password,
        },
    )

    return response


def test_health():
    response = client.get("/health")
    assert response.status_code == 200

def test_login_success():
    response = login("admin01", "123456")
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password():
    response = login("admin01", "wrong_password")
    assert response.status_code == 401


def test_login_inactive_user():
    response = login("student02", "123456")
    assert response.status_code == 403


def test_get_current_user():
    login_response = login("student01", "123456")
    token = login_response.json()["access_token"]
    response = client.get("/users/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "student01"
    assert data["role"] == "user"


def test_user_can_get_published_resources():
    login_response = login("student01", "123456")
    token = login_response.json()["access_token"]
    response = client.get("/resources",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200
    data = response.json()
    for resource in data:
        assert resource["is_published"] is True


def test_user_cannot_create_resource():
    login_response = login("student01", "123456")
    token = login_response.json()["access_token"]
    response = client.post("/resources",
        headers={
            "Authorization": f"Bearer {token}",
        },
        json={
            "title": "Test Resource",
            "description": "Test",
            "url": "https://example.com/test.pdf",
        },
    )

    assert response.status_code == 403


def test_admin_can_create_resource():
    login_response = login("admin01", "123456")
    token = login_response.json()["access_token"]
    response = client.post("/resources",
        headers={
            "Authorization": f"Bearer {token}",
        },
        json={
            "title": "New Resource",
            "description": "New learning resource",
            "url": "https://example.com/new.pdf",
        },
    )

    assert response.status_code == 201

def test_user_cannot_access_unpublished_resource():
    login_response = login("student01", "123456")
    token = login_response.json()["access_token"]
    response = client.get("/resources/3",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 404


def test_admin_can_access_unpublished_resource():
    login_response = login("admin01", "123456")
    token = login_response.json()["access_token"]
    response = client.get("/resources/3",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200


def test_user_cannot_publish_resource():
    login_response = login("student01", "123456")
    token = login_response.json()["access_token"]
    response = client.patch("/resources/3/publish",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 403


def test_admin_can_publish_resource():
    login_response = login("admin01", "123456")
    token = login_response.json()["access_token"]
    response = client.patch("/resources/3/publish",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200
    assert response.json()["is_published"] is True

def test_user_cannot_delete_resource():
    login_response = login("student01", "123456")
    token = login_response.json()["access_token"]
    response = client.delete("/resources/1",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 403