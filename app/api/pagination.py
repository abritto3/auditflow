from pydantic import BaseModel, Field


class Page(BaseModel):
    items: list
    limit: int = Field(ge=1, le=200, default=50)
    offset: int = Field(ge=0, default=0)
    total: int
