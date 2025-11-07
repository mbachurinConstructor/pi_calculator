from sqlalchemy.orm import Session 
from app.api.models import PiTask

# Macros 
MAX = 256

def create_task(db: Session, n: int, terms_needed: int) -> PiTask:
    task = PiTask(n=n, terms_needed=terms_needed)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

def update_task_progress(db: Session, task_id: str, progress: float, state: str = "PROGESS") -> PiTask:
    task = db.query(PiTask).get(task_id)

    if not task:
        return None
    
    task.progress = progress
    task.state = state 
    db.commit()
    return task

def save_result(db: Session, task_id: str, result_str: str, result_path: str = None) -> PiTask:
    task = db.query(PiTask).get(task_id)
    
    if not task:
        return None
    
    task.state = "FINISHED"
    task.progress = 1.0
    task.result_preview = result_str[:task.n + 2]
    task.result_path = result_path
    db.commit()
    return task

def set_task_failed(db: Session, task_id: str, error_message: str) -> PiTask:
    task = db.query(PiTask).get(task_id)

    if not task:
        return None
    
    task.state = "FAILED"
    task.error = error_message
    db.commit()
    return task

def get_task(db:Session, task_id: str) -> PiTask:
    return db.query(PiTask).get(task_id)
