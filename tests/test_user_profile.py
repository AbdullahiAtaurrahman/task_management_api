def test_get_user_profile(client):
    response = client.get("/api/v1/users/me")

    assert response.status_code == 200

    data = response.json()

    assert "id" in data
    assert "username" in data
    assert "email" in data


def test_update_user_profile(client):
    response = client.patch(
        "/api/v1/users/me",
        json={"username": "updated_username"},
    )

    assert response.status_code == 200
    assert response.json()["username"] == "updated_username"
