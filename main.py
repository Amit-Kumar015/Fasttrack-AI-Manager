from fastapi import FastAPI, Body, HTTPException, status
from fastapi.encoders import jsonable_encoder
from models import TaskModel, UpdateTaskModel, AIPrediction
from database import get_database 
from typing import List

from openai import OpenAI
import os 
from pydantic import BaseModel 

try:
    llm_client = OpenAI()
except Exception as e:
    print(f"Warning: Could not initialize OpenAI client. LLM features may fail. Error: {e}")


app = FastAPI(
    title="Resume Project: Task Manager (FastAPI, MongoDB, AI)",
    description="A robust CRUD API with integrated LLM functionality for data enrichment.",
    version="1.0.0",
)

tasks_collection = get_database()


@app.post("/tasks/", response_model=TaskModel, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskModel = Body(...)):
    """Create a new task."""
    task_data = jsonable_encoder(task)
    new_task = tasks_collection.insert_one(task_data)
    
    created_task = tasks_collection.find_one({"_id": new_task.inserted_id})
    
    return created_task

@app.get("/tasks/", response_model=List[TaskModel])
async def list_tasks():
    """Retrieve all tasks."""
    tasks = list(tasks_collection.find().limit(100))
    return tasks

@app.get("/tasks/{id}", response_model=TaskModel)
async def get_task(id: str):
    """Retrieve a single task by its ID."""
    try:
        if (task := tasks_collection.find_one({"_id": id})) is not None:
            return task
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task {id} not found")
    except Exception:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ID format or database error")

@app.put("/tasks/{id}", response_model=TaskModel)
async def update_task(id: str, task: UpdateTaskModel = Body(...)):
    """Update an existing task."""
    update_data = {k: v for k, v in task.dict().items() if v is not None}
    
    if len(update_data) >= 1:
        update_result = tasks_collection.update_one(
            {"_id": id}, {"$set": update_data}
        )

        if update_result.modified_count == 0:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task {id} not found or no changes made")

    if (updated_task := tasks_collection.find_one({"_id": id})) is not None:
        return updated_task

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task {id} not found after update attempt")


@app.delete("/tasks/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(id: str):
    """Delete a task."""
    delete_result = tasks_collection.delete_one({"_id": id})

    if delete_result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task {id} not found")
    
    return 


@app.post("/tasks/ai_analyze/", response_model=AIPrediction)
async def ai_analyze_task(task: TaskModel = Body(...)):
    """
    Analyzes a task title and description using an LLM to generate category, tags, and summary.
    This demonstrates **Structured Output Generation**.
    """
    prompt = f"""
    Analyze the following task and provide structured output.
    Title: {task.title}
    Description: {task.description}
    
    Instructions:
    1. Determine the main category (e.g., 'Development', 'Design', 'Admin').
    2. Suggest 3-5 relevant tags (e.g., 'fastapi', 'mongodb', 'feature').
    3. Provide a concise, 1-sentence summary.
    """

    try:
        completion = llm_client.chat.completions.create(
            model="gpt-4-turbo", 
            messages=[
                {"role": "system", "content": "You are a professional task categorization assistant. Your output must strictly be a JSON object that conforms to the provided schema."},
                {"role": "user", "content": prompt}
            ],
            response_model=AIPrediction, 
        )
        
        return completion
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, 
            detail=f"LLM API failed to process request. Check API key and service status. Error: {e}"
        )