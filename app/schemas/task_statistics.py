from pydantic import BaseModel


class TaskStatisticsResponse(BaseModel):
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    high_priority_tasks: int
    completion_percentage: float
