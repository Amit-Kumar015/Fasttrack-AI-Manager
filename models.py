from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class PyObjectId(str):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not isinstance(v, str):
            raise TypeError('ObjectId must be represented as a string')
        return v

class TaskModel(BaseModel):
    """Represents a task document in the MongoDB database."""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    title: str = Field(..., max_length=100, description="Title of the task")
    description: Optional[str] = Field(None, max_length=500)
    status: str = Field("pending", description="Status (pending, in-progress, completed)")
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        allow_population_by_field_name = True
        json_encoders = {
            PyObjectId: str,
            datetime: lambda dt: dt.isoformat()
        }
        schema_extra = {
            "example": {
                "title": "Build FastAPI Project",
                "description": "Create a task management API using MongoDB.",
                "status": "in-progress"
            }
        }

class UpdateTaskModel(BaseModel):
    """Model for updating a task, making all fields optional."""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None

    class Config:
        schema_extra = {
            "example": {
                "title": "Completed FastAPI Project",
                "status": "completed"
            }
        }

class AIPrediction(BaseModel):
    """Structured output expected from the LLM for task analysis."""
    category: str = Field(..., description="Predicted task category (e.g., Development, Design).")
    tags: List[str] = Field(..., description="List of suggested tags.")
    summary: str = Field(..., description="A concise summary of the task.")