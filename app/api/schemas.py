from pydantic import BaseModel as BM, Field 
from typing import Optional 
from datetime import datetime 

class TaskCreateResponse(BM):
    id: str
    n: int
    terms_needed: Optional[int]
    state: str

    class Config:
        from_attributes = True
    
class TaskProgressResponse(BM):
    state: str = Field(..., description = "Task state: PENDING, PROGRESS, FINISHED, FAILED")
    progress: float = Field(..., ge=0.0, le=1.0)
    result: Optional[str] = Field(None, description="Partial or full result if finished")

class PiTaskFull(BM):
    id: str
    created_at: datetime
    n: int
    state: str
    progress: float
    result_preview: Optional[str]
    result_path: Optional[str]

    class Config:
        from_attributes = True