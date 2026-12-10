import pytest


@pytest.mark.asyncio
async def test_get_user_profile(authenticated_client):
    response = await authenticated_client.get("/api/v1/Users/me")

    assert response.status_code == 200

    data = response.json()

    assert "id" in data
    assert "username" in data
    assert "email" in data


@pytest.mark.asyncio
async def test_update_user_profile(authenticated_client):
    response = await authenticated_client.patch(
        "/api/v1/Users/me",
        json={"username": "updated_username"},
    )

    assert response.status_code == 200
    assert response.json()["username"] == "updated_username"
