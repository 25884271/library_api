from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional

class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    year: Optional[int] = None
    genre: Optional[str] = None

    model_config = ConfigDict(from_attributes = True)

class BookCreate(BaseModel):
    title: str
    author: str
    year: Optional[int] = None
    genre: Optional[str] = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v):
        if v is None or v.strip() == "":
            raise ValueError ("Title must not be empty")
        return v
    
    @field_validator("author")
    @classmethod
    def author_not_empty(cls, v):
        if v is None or v.strip() == "":
            raise ValueError ("Author must not be empty")
        return v


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    year: Optional[int] = None
    genre: Optional[str] = None