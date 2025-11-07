from fastapi import FastAPI, Depends, HTTPException, Query 
from sqlalchemy.orm import Session 
from app.api import crud, schemas, db as database
from app.worker.tasks import calculate_pi
import math
from app.algorithms.chudnovsky import terms_needed

# Macros
MAX_DIGITS = int(1_000_000_000)
READ_DIGITS = 256

app = FastAPI(
    title="Pi Calculator API",
    docs_url="/docs",
    redoc_url=None,
    swagger_ui_parameters={
        "defaultModelsExpandDepth": -1,  
        "docExpansion": "none",
        "defaultModeExpandDepth": -1,
        "showExtensions": False,
        "showCommonExtensions" : False,
        "deepLinking":False,
    }
)

@app.on_event("startup")
def on_startup():
    database.Base.metadata.create_all(bind=database.engine)

@app.post("/calculate_pi", response_model=schemas.TaskCreateResponse)
def calculate_pi_endpoint(
    n: int = Query(..., gt=0),
    db: Session = Depends(database.get_db)
) -> schemas.TaskCreateResponse:
    if n > MAX_DIGITS:
        raise HTTPException(status_code=400, detail=f"too large (max {MAX_DIGITS})")
    
    terms_needed = math.ceil(n / 14.181647462725477)

    task = crud.create_task(db, n=n, terms_needed=terms_needed)
    calculate_pi.apply_async(args=[task.id, n])

    return schemas.TaskCreateResponse(
        id=task.id,
        n=task.n,
        terms_needed=task.terms_needed,
        state=task.state
    )

@app.get("/check_progress", response_model=schemas.TaskProgressResponse)
def check_progress_endpoint(task_id: str, db: Session = Depends(database.get_db)):
    task = crud.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if task.state=="FINISHED":
        if task.result_path:
            try:
                with open(task.result_path, "r") as f:
                    pi_str = f.read(READ_DIGITS)
            except FileNotFoundError:
                pi_str = task.result_preview or "file missing"
        
        else:
            pi_str = task.result_preview
        
        return schemas.TaskProgressResponse(
            state="FINISHED",
            progress=1.0,
            result = pi_str
        )
    
    elif task.state=="FAILED":
        raise HTTPException(status_code = 500, detail=f"Task failed: {task.error}")
    
    else:
        return schemas.TaskProgressResponse(
            state = task.state,
            progress = task.progress or None
        )