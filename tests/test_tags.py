import pytest
from uuid import uuid4

AUTH_URL = "/api/v1/auth"
TAGS_URL = "/api/v1/tags"


def unique_user():
    suffix = uuid4().hex[:8]

    return {
        "username": f"user_{suffix}",
        "email": f"user_{suffix}@example.com",
        "password": "StrongPass123",
    }


async def create_user_and_get_token(client):
    user_data = unique_user()

    register_response = await client.post(
        f"{AUTH_URL}/register",
        json=user_data,
    )

    assert register_response.status_code == 201

    login_response = await client.post(
        f"{AUTH_URL}/login",
        data={
            "username": user_data["email"],
            "password": user_data["password"],
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_tag(client):
    headers = await create_user_and_get_token(client)

    response = await client.post(
        TAGS_URL,
        json={"name": "Urgent"},
        headers=headers,
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Urgent"
    assert "id" in response.json()
    assert "user_id" in response.json()
