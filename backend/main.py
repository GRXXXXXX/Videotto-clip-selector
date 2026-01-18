"""
Videotto Clip Selector - FastAPI Backend
Analyzes videos and identifies the top 3 clips using multi-dimensional scoring.
"""

import os
import uuid
import asyncio
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import aiofiles

from clip_analyzer import ClipAnalyzer

# Initialize FastAPI app
app = FastAPI(
    title="Videotto Clip Selector API",
    description="Analyze videos and identify the top 3 clips",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory task storage (for demo purposes)
tasks = {}

# Ensure uploads directory exists
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


class TaskStatus(BaseModel):
    task_id: str
    status: str  # processing, completed, failed
    progress: int  # 0-100
    current_step: str
    created_at: str
    clips: Optional[list] = None
    error: Optional[str] = None


class ClipResult(BaseModel):
    rank: int
    start_time: str
    end_time: str
    start_seconds: float
    end_seconds: float
    score: float
    explanation: str


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Videotto Clip Selector API is running", "version": "1.0.0"}


@app.post("/api/upload")
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """
    Upload a video file and start analysis.
    Returns a task_id for tracking progress.
    """
    # Validate file type
    allowed_extensions = [".mp4", ".mov", ".avi", ".mkv", ".webm"]
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Generate task ID and save file
    task_id = str(uuid.uuid4())[:8]
    file_path = os.path.join(UPLOAD_DIR, f"{task_id}{file_ext}")
    
    # Save uploaded file
    async with aiofiles.open(file_path, 'wb') as out_file:
        content = await file.read()
        await out_file.write(content)
    
    # Initialize task status
    tasks[task_id] = {
        "task_id": task_id,
        "status": "processing",
        "progress": 0,
        "current_step": "Video uploaded, starting analysis...",
        "created_at": datetime.now().isoformat(),
        "file_path": file_path,
        "clips": None,
        "error": None
    }
    
    # Start background processing
    background_tasks.add_task(process_video, task_id, file_path)
    
    return {
        "task_id": task_id,
        "message": "Video uploaded successfully. Processing started.",
        "status_url": f"/api/status/{task_id}"
    }


async def process_video(task_id: str, file_path: str):
    """
    Background task to process video and extract top clips.
    """
    try:
        analyzer = ClipAnalyzer()
        
        # Update progress callback
        def update_progress(progress: int, step: str):
            tasks[task_id]["progress"] = progress
            tasks[task_id]["current_step"] = step
        
        # Analyze video
        clips = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: analyzer.analyze(file_path, update_progress)
        )
        
        # Update task with results
        tasks[task_id]["status"] = "completed"
        tasks[task_id]["progress"] = 100
        tasks[task_id]["current_step"] = "Analysis complete"
        tasks[task_id]["clips"] = clips
        
    except Exception as e:
        tasks[task_id]["status"] = "failed"
        tasks[task_id]["error"] = str(e)
        tasks[task_id]["current_step"] = f"Error: {str(e)}"


@app.get("/api/status/{task_id}")
async def get_status(task_id: str):
    """
    Get the processing status of a video analysis task.
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks[task_id]
    return TaskStatus(
        task_id=task["task_id"],
        status=task["status"],
        progress=task["progress"],
        current_step=task["current_step"],
        created_at=task["created_at"],
        clips=task["clips"],
        error=task["error"]
    )


@app.get("/api/results/{task_id}")
async def get_results(task_id: str):
    """
    Get the analysis results for a completed task.
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks[task_id]
    
    if task["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Task is not completed. Current status: {task['status']}"
        )
    
    return {
        "task_id": task_id,
        "status": "completed",
        "clips": task["clips"]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
