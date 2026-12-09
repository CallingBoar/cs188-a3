import pytest

from cs188_a3.app import create_app

# @pytest.fixture
# def client():
#     app = create_app()
#     app.testing = True
#     with app.test_client() as client:
#         yield client

@pytest.fixture
def client(tmp_path):
    db_path = tmp_path / "test_database.db"
    app = create_app()
    app.testing = True
    app.config["DATABASE"] = str(db_path)
    with app.test_client() as client:
        yield client

def test_hello(client):
    response = client.get('/')
    assert response.status_code == 200
    assert response.json["latitude"] == 41.591976165771484

def test_profile_requires_auth(client):
    response = client.get('/profile', base_url="https://localhost")
    assert response.status_code == 401

def test_profile_with_valid_auth(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )

    response = client.get(
        '/profile',
        auth=("testuser", "testpass123"),
        base_url="https://localhost",
    )

    assert response.status_code == 200
    assert "testuser" in response.json["message"]

def test_profile_duplicates(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )

    response = client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123456"},
        base_url="https://localhost",
    )

    assert response.status_code == 409
    assert response.json["message"] == "User testuser already exists"

def test_profile_deletion(client):
    response = client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
    )

    response = client.delete(
        '/profile',
        auth=("testuser", "testpass123"),
    )

    assert response.status_code == 200

def test_making_location(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )

    response = client.put(
        '/all_locations',
        json={"latitude": "20", "longitude": "26"},
        auth=("testuser", "testpass123"),
    )

    assert response.status_code == 201
    assert response.json["message"] == "User testuser successfully added location at 20, 26 with location id 1"

def test_invalid_location_1(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )

    response = client.put(
        '/all_locations',
        json={"latitude": "200", "longitude": "26"},
        auth=("testuser", "testpass123"),
    )

    assert response.status_code == 400
    assert response.json["message"] == "Invalid value for latitude. Expected a float in range between -90 and 90, but was given 200"

def test_invalid_location_2(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )

    response = client.put(
        '/all_locations',
        json={"latitude": "my house", "longitude": "26"},
        auth=("testuser", "testpass123"),
    )

    assert response.status_code == 400
    assert response.json["message"] == "Invalid value for latitude. Expected a float in range between -90 and 90, but was given my house"

def test_invalid_location_3(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )

    response = client.put(
        '/all_locations',
        json={"latitude": "20", "longitude": "-260"},
        auth=("testuser", "testpass123"),
    )

    assert response.status_code == 400
    assert response.json["message"] == "Invalid value for longitude. Expected a float in range between -180 and 180, but was given -260"

def test_invalid_location_4(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )

    response = client.put(
        '/all_locations',
        json={"latitude": "20", "longitude": "my house"},
        auth=("testuser", "testpass123"),
    )

    assert response.status_code == 400
    assert response.json["message"] == "Invalid value for longitude. Expected a float in range between -180 and 180, but was given my house"

def test_get_locations(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )

    response = client.put(
        '/all_locations',
        json={"latitude": "20", "longitude": "26"},
        auth=("testuser", "testpass123"),
    )

    response = client.get(
        'all_locations',
        auth=("testuser", "testpass123")
    )

    print(response)
    assert response.status_code == 200
    assert "current precipitation" in response.json[0]

def test_get_one_location(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )
    
    client.put(
        '/all_locations',
        json={"latitude": "20", "longitude": "26"},
        auth=("testuser", "testpass123"),
        )
    
    client.put(
        '/all_locations',
        json={"latitude": "50", "longitude": "26"},
        auth=("testuser", "testpass123"),
        )

    response = client.get(
        'locations/2',
        auth=("testuser", "testpass123")
    )

    assert response.status_code == 200
    assert round(response.json["latitude"], 0) == 50

def test_require_ownership_to_get_locations(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )

    client.post(
            '/profile',
            json={"user_name": "testuser2", "pass_word": "testpass123"},
            base_url="https://localhost",
        )
    
    client.put(
            '/all_locations',
            json={"latitude": "20", "longitude": "26"},
            auth=("testuser", "testpass123"),
        )
    
    client.put(
            '/all_locations',
            json={"latitude": "50", "longitude": "26"},
            auth=("testuser2", "testpass123"),
        )

    response = client.get(
        'locations/2',
        auth=("testuser", "testpass123")
    )

    assert response.status_code == 403

def test_location_dne(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )

    response = client.get(
        'locations/1',
        auth=("testuser", "testpass123")
    )

    assert response.status_code == 404

def test_updating_location(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )
    
    client.put(
            '/all_locations',
        json={"latitude": "20", "longitude": "26"},
        auth=("testuser", "testpass123"),
        )

    response = client.patch(
        'locations/1',
        json={"latitude": "80", "longitude": "10"},
        auth=("testuser", "testpass123")
    )

    assert response.status_code == 200
    assert response.json["message"] == "User testuser's location with id 1 successfully updated to 80, 10"

def test_invalid_location_5(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )
    
    client.put(
            '/all_locations',
        json={"latitude": "20", "longitude": "26"},
        auth=("testuser", "testpass123"),
        )

    response = client.patch(
        'locations/1',
        json={"latitude": "10000", "longitude": "10"},
        auth=("testuser", "testpass123")
    )

    assert response.status_code == 400
    assert response.json["message"] == "Invalid value for latitude. Expected a float in range between -90 and 90, but was given 10000"

def test_invalid_location_6(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )
    
    client.put(
            '/all_locations',
        json={"latitude": "20", "longitude": "26"},
        auth=("testuser", "testpass123"),
        )

    response = client.patch(
        'locations/1',
        json={"latitude": "Arbys", "longitude": "10"},
        auth=("testuser", "testpass123")
    )

    assert response.status_code == 400
    assert response.json["message"] == "Invalid value for latitude. Expected a float in range between -90 and 90, but was given Arbys"

def test_invalid_location_7(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )
    
    client.put(
            '/all_locations',
        json={"latitude": "20", "longitude": "26"},
        auth=("testuser", "testpass123"),
        )

    response = client.patch(
        'locations/1',
        json={"latitude": "30", "longitude": "10000"},
        auth=("testuser", "testpass123")
    )

    assert response.status_code == 400
    assert response.json["message"] == "Invalid value for longitude. Expected a float in range between -90 and 90, but was given 10000"

def test_invalid_location_8(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )
    
    client.put(
            '/all_locations',
        json={"latitude": "20", "longitude": "26"},
        auth=("testuser", "testpass123"),
        )

    response = client.patch(
        'locations/1',
        json={"latitude": "30", "longitude": "Arbys"},
        auth=("testuser", "testpass123")
    )

    assert response.status_code == 400
    assert response.json["message"] == "Invalid value for longitude. Expected a float in range between -90 and 90, but was given Arbys"

def test_deleting_location(client):
    client.post(
        '/profile',
        json={"user_name": "testuser", "pass_word": "testpass123"},
        base_url="https://localhost",
    )
    
    client.put(
            '/all_locations',
        json={"latitude": "20", "longitude": "26"},
        auth=("testuser", "testpass123"),
        )

    response = client.delete(
        'locations/1',
        auth=("testuser", "testpass123")
    )

    assert response.status_code == 200
    assert response.json["message"] == "User testuser's location with id 1 successfully deleted"