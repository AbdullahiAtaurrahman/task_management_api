import pytest

from tests.test_tasks import create_user_and_get_token


@pytest.mark.asyncio
async def test_task_statistics_with_no_tasks(client):
    headers = await create_user_and_get_token(client)

    response = await client.get(
        "/api/v1/tasks/statistics",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    print(data)

    assert data["total_tasks"] == 0
    assert data["completed_tasks"] == 0
    assert data["pending_tasks"] == 0
    assert data["high_priority_tasks"] == 0
    assert data["completion_percentage"] == 0
