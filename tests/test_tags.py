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


@pytest.mark.asyncio
async def test_get_tags(client):
    headers = await create_user_and_get_token(client)

    await client.post(
        TAGS_URL,
        json={"name": "Urgent"},
        headers=headers,
    )

    await client.post(
        TAGS_URL,
        json={"name": "Important"},
        headers=headers,
    )

    response = await client.get(
        TAGS_URL,
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["name"] == "Urgent"
    assert response.json()[1]["name"] == "Important"


@pytest.mark.asyncio
async def test_get_tag_by_id(client):
    headers = await create_user_and_get_token(client)

    create_response = await client.post(
        TAGS_URL,
        json={"name": "Urgent"},
        headers=headers,
    )

    tag_id = create_response.json()["id"]

    response = await client.get(
        f"{TAGS_URL}/{tag_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == tag_id
    assert response.json()["name"] == "Urgent"


@pytest.mark.asyncio
async def test_user_cannot_access_another_users_tag(client):
    user1_headers = await create_user_and_get_token(client)
    user2_headers = await create_user_and_get_token(client)

    create_response = await client.post(
        TAGS_URL,
        json={"name": "Private"},
        headers=user1_headers,
    )

    tag_id = create_response.json()["id"]

    response = await client.get(
        f"{TAGS_URL}/{tag_id}",
        headers=user2_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == f"Tag with ID {tag_id} not found"


@pytest.mark.asyncio
async def test_user_cannot_create_duplicate_tag(client):
    headers = await create_user_and_get_token(client)

    first_response = await client.post(
        TAGS_URL,
        json={"name": "Urgent"},
        headers=headers,
    )

    second_response = await client.post(
        TAGS_URL,
        json={"name": "Urgent"},
        headers=headers,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == ("A tag with this name already exists")
