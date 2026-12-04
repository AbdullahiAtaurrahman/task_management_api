import pytest

from uuid import uuid4
import pytest

AUTH_URL = "/api/v1/auth"
CATEGORIES_URL = "/api/v1/categories"
CATEGORIES_URL = "/api/v1/categories"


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
async def test_create_category(client):
    headers = await create_user_and_get_token(client)

    response = await client.post(
        CATEGORIES_URL,
        json={"name": "Work"},
        headers=headers,
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Work"
    assert "id" in response.json()
    assert "user_id" in response.json()


@pytest.mark.asyncio
async def test_get_categories(client):
    headers = await create_user_and_get_token(client)

    await client.post(
        CATEGORIES_URL,
        json={"name": "Work"},
        headers=headers,
    )

    await client.post(
        CATEGORIES_URL,
        json={"name": "Personal"},
        headers=headers,
    )

    response = await client.get(
        CATEGORIES_URL,
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["name"] == "Work"
    assert response.json()[1]["name"] == "Personal"


@pytest.mark.asyncio
async def test_get_category_by_id(client):
    headers = await create_user_and_get_token(client)

    create_response = await client.post(
        CATEGORIES_URL,
        json={"name": "Work"},
        headers=headers,
    )

    category_id = create_response.json()["id"]

    response = await client.get(
        f"{CATEGORIES_URL}/{category_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == category_id
    assert response.json()["name"] == "Work"


@pytest.mark.asyncio
async def test_user_cannot_access_another_users_category(client):
    user1_headers = await create_user_and_get_token(client)
    user2_headers = await create_user_and_get_token(client)

    create_response = await client.post(
        CATEGORIES_URL,
        json={"name": "Private"},
        headers=user1_headers,
    )

    category_id = create_response.json()["id"]

    response = await client.get(
        f"{CATEGORIES_URL}/{category_id}",
        headers=user2_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == f"Category with ID {category_id} not found"


@pytest.mark.asyncio
async def test_user_cannot_create_duplicate_category(client):
    headers = await create_user_and_get_token(client)

    first_response = await client.post(
        CATEGORIES_URL,
        json={"name": "Work"},
        headers=headers,
    )

    second_response = await client.post(
        CATEGORIES_URL,
        json={"name": "Work"},
        headers=headers,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409
