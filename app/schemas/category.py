from pydantic import BaseModel, ConfigDict, Field


class Category(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class categoryResponse(BaseModel):

    id: int
    name: str
    user_id: int

    model_config = ConfigDict(from_attributes=True)
