from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from pydantic_mongo import ObjectIdField


class BookStatus(str, Enum):
    available = "available"
    issued = "issued"


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=500)
    status: BookStatus
    year: int = Field(ge=1000, le=2026)


class Book(BookCreate):
    id: Optional[ObjectIdField] = Field(alias="_id")

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )
