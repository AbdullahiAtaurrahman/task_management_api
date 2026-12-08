from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

TASKS_URL = "/api/v1/tasks"
AUTH_URL = "/api/v1/auth"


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


def valid_task_data():
    return {
        "title": "Complete project",
        "description": "Finish the API project",
        "priority": "medium",
        "completed": False,
        "due_date": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
    }


@pytest.mark.asyncio
async def test_get_tasks(client):
    headers = await create_user_and_get_token(client)

    response = await client.get(
        TASKS_URL,
        headers=headers,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert response.json() == []


@pytest.mark.asyncio
async def test_create_task(client):
    headers = await create_user_and_get_token(client)
    task_data = valid_task_data()

    response = await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["title"] == task_data["title"]
    assert data["description"] == task_data["description"]
    assert data["priority"] == task_data["priority"]
    assert data["completed"] is False
    assert data["user_id"] is not None


@pytest.mark.asyncio
async def test_get_task_by_id(client):
    headers = await create_user_and_get_token(client)

    create_response = await client.post(
        TASKS_URL,
        json=valid_task_data(),
        headers=headers,
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = await client.get(
        f"{TASKS_URL}/{task_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == task_id


@pytest.mark.asyncio
async def test_update_task(client):
    headers = await create_user_and_get_token(client)

    create_response = await client.post(
        TASKS_URL,
        json=valid_task_data(),
        headers=headers,
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = await client.patch(
        f"{TASKS_URL}/{task_id}",
        json={
            "title": "Updated task title",
            "completed": True,
        },
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Updated task title"
    assert data["completed"] is True


@pytest.mark.asyncio
async def test_delete_task(client):
    headers = await create_user_and_get_token(client)

    create_response = await client.post(
        TASKS_URL,
        json=valid_task_data(),
        headers=headers,
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = await client.delete(
        f"{TASKS_URL}/{task_id}",
        headers=headers,
    )

    assert response.status_code == 204


@pytest.mark.asyncio
async def test_get_nonexistent_task(client):
    headers = await create_user_and_get_token(client)

    response = await client.get(
        f"{TASKS_URL}/999999",
        headers=headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_nonexistent_task(client):
    headers = await create_user_and_get_token(client)

    response = await client.patch(
        f"{TASKS_URL}/999999",
        json={"title": "Updated title"},
        headers=headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_nonexistent_task(client):
    headers = await create_user_and_get_token(client)

    response = await client.delete(
        f"{TASKS_URL}/999999",
        headers=headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_task_without_authentication(client):
    response = await client.post(
        TASKS_URL,
        json=valid_task_data(),
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_tasks_without_authentication(client):
    response = await client.get(TASKS_URL)

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_task_with_invalid_priority(client):
    headers = await create_user_and_get_token(client)
    task_data = valid_task_data()
    task_data["priority"] = "urgent"

    response = await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_task_with_blank_title(client):
    headers = await create_user_and_get_token(client)
    task_data = valid_task_data()
    task_data["title"] = "   "

    response = await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_update_task_with_null_title(client):
    headers = await create_user_and_get_token(client)

    create_response = await client.post(
        TASKS_URL,
        json=valid_task_data(),
        headers=headers,
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = await client.patch(
        f"{TASKS_URL}/{task_id}",
        json={"title": None},
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_user_cannot_access_another_users_task(client):
    user_a_headers = await create_user_and_get_token(client)
    user_b_headers = await create_user_and_get_token(client)

    create_response = await client.post(
        TASKS_URL,
        json=valid_task_data(),
        headers=user_a_headers,
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = await client.get(
        f"{TASKS_URL}/{task_id}",
        headers=user_b_headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_user_cannot_update_another_users_task(client):
    user_a_headers = await create_user_and_get_token(client)
    user_b_headers = await create_user_and_get_token(client)

    create_response = await client.post(
        TASKS_URL,
        json=valid_task_data(),
        headers=user_a_headers,
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = await client.patch(
        f"{TASKS_URL}/{task_id}",
        json={"title": "Unauthorized update"},
        headers=user_b_headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_user_cannot_delete_another_users_task(client):
    user_a_headers = await create_user_and_get_token(client)
    user_b_headers = await create_user_and_get_token(client)

    create_response = await client.post(
        TASKS_URL,
        json=valid_task_data(),
        headers=user_a_headers,
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = await client.delete(
        f"{TASKS_URL}/{task_id}",
        headers=user_b_headers,
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_completed_tasks(client):
    headers = await create_user_and_get_token(client)

    task_data = valid_task_data()
    task_data["completed"] = True

    create_response = await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    assert create_response.status_code == 201

    response = await client.get(
        f"{TASKS_URL}?completed=true",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["completed"] is True


@pytest.mark.asyncio
async def test_completed_tasks_are_filtered_by_user(client):
    user_a_headers = await create_user_and_get_token(client)
    user_b_headers = await create_user_and_get_token(client)

    task_data = valid_task_data()
    task_data["completed"] = True

    create_response = await client.post(
        TASKS_URL,
        json=task_data,
        headers=user_a_headers,
    )

    assert create_response.status_code == 201

    response = await client.get(
        f"{TASKS_URL}?completed=true",
        headers=user_b_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_get_tasks_by_priority(client):
    headers = await create_user_and_get_token(client)

    await client.post(
        "/api/v1/tasks",
        json={
            "title": "High priority task",
            "priority": "high",
        },
        headers=headers,
    )

    await client.post(
        "/api/v1/tasks",
        json={
            "title": "Low priority task",
            "priority": "low",
        },
        headers=headers,
    )

    response = await client.get(
        "/api/v1/tasks?priority=high",
        headers=headers,
    )

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["priority"] == "high"


@pytest.mark.asyncio
async def test_get_tasks_newest_first(client):
    headers = await create_user_and_get_token(client)

    await client.post(
        TASKS_URL,
        json={
            "title": "First task",
            "priority": "low",
        },
        headers=headers,
    )

    await client.post(
        TASKS_URL,
        json={
            "title": "Second task",
            "priority": "high",
        },
        headers=headers,
    )

    response = await client.get(
        TASKS_URL,
        headers=headers,
    )

    assert response.status_code == 200

    tasks = response.json()

    for task in tasks:
        print(task["title"], task["created_at"])

    assert tasks[0]["title"] == "Second task"
    assert tasks[1]["title"] == "First task"


@pytest.mark.asyncio
async def test_get_tasks_oldest_first(client):
    headers = await create_user_and_get_token(client)

    await client.post(
        TASKS_URL,
        json={
            "title": "First task",
            "priority": "low",
        },
        headers=headers,
    )

    await client.post(
        TASKS_URL,
        json={
            "title": "Second task",
            "priority": "high",
        },
        headers=headers,
    )

    response = await client.get(
        f"{TASKS_URL}?sort_order=oldest",
        headers=headers,
    )

    assert response.status_code == 200

    tasks = response.json()

    assert tasks[0]["title"] == "First task"
    assert tasks[1]["title"] == "Second task"


@pytest.mark.asyncio
async def test_search_tasks_by_title(client):
    headers = await create_user_and_get_token(client)

    await client.post(
        TASKS_URL,
        json={
            "title": "Complete Python project",
            "priority": "high",
        },
        headers=headers,
    )

    await client.post(
        TASKS_URL,
        json={
            "title": "Read a programming book",
            "priority": "low",
        },
        headers=headers,
    )

    response = await client.get(
        f"{TASKS_URL}?search=python",
        headers=headers,
    )

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["title"] == "Complete Python project"


@pytest.mark.asyncio
async def test_get_tasks_with_pagination(client):
    headers = await create_user_and_get_token(client)

    for i in range(5):
        response = await client.post(
            TASKS_URL,
            json={
                "title": f"Task {i}",
                "priority": "medium",
            },
            headers=headers,
        )
        assert response.status_code == 201

    response = await client.get(
        f"{TASKS_URL}?skip=0&limit=2",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_get_tasks_with_skip(client):
    headers = await create_user_and_get_token(client)

    for i in range(5):
        response = await client.post(
            TASKS_URL,
            json={
                "title": f"Task {i}",
                "priority": "medium",
            },
            headers=headers,
        )
        assert response.status_code == 201

    response = await client.get(
        f"{TASKS_URL}?skip=2&limit=10",
        headers=headers,
    )

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 3
    assert tasks[0]["title"] == "Task 2"
    assert tasks[1]["title"] == "Task 1"
    assert tasks[2]["title"] == "Task 0"


@pytest.mark.asyncio
async def test_get_tasks_rejects_negative_skip(client):
    headers = await create_user_and_get_token(client)

    response = await client.get(
        f"{TASKS_URL}?skip=-1",
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_tasks_rejects_invalid_limit(client):
    headers = await create_user_and_get_token(client)

    response = await client.get(
        f"{TASKS_URL}?limit=0",
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_task_statistics(client):
    headers = await create_user_and_get_token(client)

    # Create two tasks
    first_task = await client.post(
        TASKS_URL,
        json={
            "title": "Complete project",
            "description": "Finish the API project",
            "priority": "high",
        },
        headers=headers,
    )

    second_task = await client.post(
        TASKS_URL,
        json={
            "title": "Read documentation",
            "description": "Study FastAPI documentation",
            "priority": "medium",
        },
        headers=headers,
    )

    # Get the first task's actual ID
    first_task_id = first_task.json()["id"]

    # Mark the first task as completed
    await client.patch(
        f"{TASKS_URL}/{first_task_id}",
        json={"completed": True},
        headers=headers,
    )

    # Mark the first task as completed
    await client.patch(
        f"{TASKS_URL}/1",
        json={"completed": True},
        headers=headers,
    )

    response = await client.get(
        f"{TASKS_URL}/statistics",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total_tasks"] == 2
    assert response.json()["completed_tasks"] == 1
    assert response.json()["pending_tasks"] == 1


@pytest.mark.asyncio
async def test_task_statistics_are_user_specific(client):
    # Create two different users
    user_a_headers = await create_user_and_get_token(client)
    user_b_headers = await create_user_and_get_token(client)

    # User A creates two tasks
    await client.post(
        TASKS_URL,
        json={"title": "User A Task 1", "priority": "high"},
        headers=user_a_headers,
    )

    await client.post(
        TASKS_URL,
        json={"title": "User A Task 2", "priority": "medium"},
        headers=user_a_headers,
    )

    # User B creates one task
    await client.post(
        TASKS_URL,
        json={"title": "User B Task 1", "priority": "low"},
        headers=user_b_headers,
    )

    # Get User A's statistics
    response_a = await client.get(
        f"{TASKS_URL}/statistics",
        headers=user_a_headers,
    )

    # Get User B's statistics
    response_b = await client.get(
        f"{TASKS_URL}/statistics",
        headers=user_b_headers,
    )

    assert response_a.status_code == 200
    assert response_b.status_code == 200

    assert response_a.json()["total_tasks"] == 2
    assert response_b.json()["total_tasks"] == 1


@pytest.mark.asyncio
async def test_get_task_statistics_unauthenticated(client):
    response = await client.get(f"{TASKS_URL}/statistics")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


@pytest.mark.asyncio
async def test_create_task_with_category(client):
    headers = await create_user_and_get_token(client)

    category_response = await client.post(
        "/api/v1/categories",
        json={"name": "Work"},
        headers=headers,
    )

    assert category_response.status_code == 201

    category_id = category_response.json()["id"]

    task_response = await client.post(
        TASKS_URL,
        json={
            "title": "Complete project",
            "priority": "high",
            "category_id": category_id,
        },
        headers=headers,
    )

    assert task_response.status_code == 201
    assert task_response.json()["category_id"] == category_id


@pytest.mark.asyncio
async def test_user_cannot_assign_another_users_category(client):
    user_a_headers = await create_user_and_get_token(client)
    user_b_headers = await create_user_and_get_token(client)

    category_response = await client.post(
        "/api/v1/categories",
        json={"name": "Private"},
        headers=user_a_headers,
    )

    category_id = category_response.json()["id"]

    task_response = await client.post(
        TASKS_URL,
        json={
            "title": "Attempt to use another user's category",
            "priority": "high",
            "category_id": category_id,
        },
        headers=user_b_headers,
    )

    assert task_response.status_code == 404
    assert task_response.json()["detail"] == "Category not found"


@pytest.mark.asyncio
async def test_update_task_category(client):
    headers = await create_user_and_get_token(client)

    # Create two categories
    first_category = await client.post(
        "/api/v1/categories",
        json={"name": "Work"},
        headers=headers,
    )

    second_category = await client.post(
        "/api/v1/categories",
        json={"name": "Personal"},
        headers=headers,
    )

    first_category_id = first_category.json()["id"]
    second_category_id = second_category.json()["id"]

    # Create a task with the first category
    task_response = await client.post(
        TASKS_URL,
        json={
            "title": "Complete assignment",
            "priority": "medium",
            "category_id": first_category_id,
        },
        headers=headers,
    )

    task_id = task_response.json()["id"]

    # Update the task to the second category
    update_response = await client.patch(
        f"{TASKS_URL}/{task_id}",
        json={"category_id": second_category_id},
        headers=headers,
    )

    assert update_response.status_code == 200
    assert update_response.json()["category_id"] == second_category_id


@pytest.mark.asyncio
async def test_remove_category_from_task(client):
    headers = await create_user_and_get_token(client)

    category_response = await client.post(
        "/api/v1/categories",
        json={"name": "Work"},
        headers=headers,
    )

    category_id = category_response.json()["id"]

    task_response = await client.post(
        TASKS_URL,
        json={
            "title": "Finish documentation",
            "priority": "medium",
            "category_id": category_id,
        },
        headers=headers,
    )

    task_id = task_response.json()["id"]

    update_response = await client.patch(
        f"{TASKS_URL}/{task_id}",
        json={"category_id": None},
        headers=headers,
    )

    assert update_response.status_code == 200
    assert update_response.json()["category_id"] is None


@pytest.mark.asyncio
async def test_create_task_with_tags(client):
    headers = await create_user_and_get_token(client)

    # Create two tags
    first_tag = await client.post(
        "/api/v1/tags",
        json={"name": "Urgent"},
        headers=headers,
    )

    second_tag = await client.post(
        "/api/v1/tags",
        json={"name": "Work"},
        headers=headers,
    )

    tag_ids = [
        first_tag.json()["id"],
        second_tag.json()["id"],
    ]

    # Create a task with both tags
    task_data = valid_task_data()
    task_data["tag_ids"] = tag_ids

    response = await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert set(data["tag_ids"]) == set(tag_ids)


@pytest.mark.asyncio
async def test_create_task_with_another_users_tag_fails(client):
    user_one_headers = await create_user_and_get_token(client)
    user_two_headers = await create_user_and_get_token(client)

    tag_response = await client.post(
        "/api/v1/tags",
        json={"name": "Private"},
        headers=user_one_headers,
    )

    tag_id = tag_response.json()["id"]

    task_data = valid_task_data()
    task_data["tag_ids"] = [tag_id]

    response = await client.post(
        TASKS_URL,
        json=task_data,
        headers=user_two_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "One or more tags were not found"


@pytest.mark.asyncio
async def test_update_task_tags(client):
    headers = await create_user_and_get_token(client)

    first_tag = await client.post(
        "/api/v1/tags",
        json={"name": "Urgent"},
        headers=headers,
    )

    second_tag = await client.post(
        "/api/v1/tags",
        json={"name": "Work"},
        headers=headers,
    )

    task_data = valid_task_data()
    task_data["tag_ids"] = [first_tag.json()["id"]]

    create_response = await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    task_id = create_response.json()["id"]

    update_response = await client.patch(
        f"{TASKS_URL}/{task_id}",
        json={"tag_ids": [second_tag.json()["id"]]},
        headers=headers,
    )

    assert update_response.status_code == 200
    assert update_response.json()["tag_ids"] == [second_tag.json()["id"]]


@pytest.mark.asyncio
async def test_remove_all_tags_from_task(client):
    headers = await create_user_and_get_token(client)

    tag_response = await client.post(
        "/api/v1/tags",
        json={"name": "Urgent"},
        headers=headers,
    )

    task_data = valid_task_data()
    task_data["tag_ids"] = [tag_response.json()["id"]]

    create_response = await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    task_id = create_response.json()["id"]

    update_response = await client.patch(
        f"{TASKS_URL}/{task_id}",
        json={"tag_ids": []},
        headers=headers,
    )

    assert update_response.status_code == 200
    assert update_response.json()["tag_ids"] == []


@pytest.mark.asyncio
async def test_filter_tasks_with_invalid_priority(client):
    headers = await create_user_and_get_token(client)

    response = await client.get(
        TASKS_URL,
        params={"priority": "urgent"},
        headers=headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_filter_tasks_by_completed_status(client):
    headers = await create_user_and_get_token(client)

    task_data = valid_task_data()
    task_data["completed"] = True

    await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    response = await client.get(
        TASKS_URL,
        params={"completed": True},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["completed"] is True


@pytest.mark.asyncio
async def test_filter_tasks_by_priority(client):
    headers = await create_user_and_get_token(client)

    task_data = valid_task_data()
    task_data["priority"] = "high"

    await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    response = await client.get(
        TASKS_URL,
        params={"priority": "high"},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["priority"] == "high"


@pytest.mark.asyncio
async def test_search_tasks_by_title(client):
    headers = await create_user_and_get_token(client)

    task_data = valid_task_data()
    task_data["title"] = "Complete FastAPI project"

    await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    response = await client.get(
        TASKS_URL,
        params={"search": "FastAPI"},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert "FastAPI" in response.json()[0]["title"]


@pytest.mark.asyncio
async def test_sort_tasks_oldest_first(client):
    headers = await create_user_and_get_token(client)

    first_task = valid_task_data()
    first_task["title"] = "First task"

    second_task = valid_task_data()
    second_task["title"] = "Second task"

    await client.post(TASKS_URL, json=first_task, headers=headers)
    await client.post(TASKS_URL, json=second_task, headers=headers)

    response = await client.get(
        TASKS_URL,
        params={"sort_order": "oldest"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()[0]["title"] == "First task"
    assert response.json()[1]["title"] == "Second task"


@pytest.mark.asyncio
async def test_limit_tasks(client):
    headers = await create_user_and_get_token(client)

    for number in range(3):
        task_data = valid_task_data()
        task_data["title"] = f"Task {number}"

        await client.post(
            TASKS_URL,
            json=task_data,
            headers=headers,
        )

    response = await client.get(
        TASKS_URL,
        params={"limit": 2},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_skip_tasks(client):
    headers = await create_user_and_get_token(client)

    for number in range(3):
        task_data = valid_task_data()
        task_data["title"] = f"Task {number}"

        await client.post(
            TASKS_URL,
            json=task_data,
            headers=headers,
        )

    response = await client.get(
        TASKS_URL,
        params={"skip": 2},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


@pytest.mark.asyncio
async def test_combine_task_filters(client):
    headers = await create_user_and_get_token(client)

    task_data = valid_task_data()
    task_data["completed"] = True
    task_data["priority"] = "high"
    task_data["title"] = "Important completed task"

    await client.post(
        TASKS_URL,
        json=task_data,
        headers=headers,
    )

    response = await client.get(
        TASKS_URL,
        params={
            "completed": True,
            "priority": "high",
            "search": "Important",
        },
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

    task = response.json()[0]

    assert task["completed"] is True
    assert task["priority"] == "high"
    assert "Important" in task["title"]
