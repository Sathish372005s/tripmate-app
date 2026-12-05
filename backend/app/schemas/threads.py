import uuid
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class ThreadCreate(BaseModel):
    title: str = Field(default="New trip", min_length=1, max_length=200)

class ThreadUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)

class ThreadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime