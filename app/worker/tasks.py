from celery import shared_task, current_task
from app.algorithms.chudnovsky import compute_pi
from app.api.crud import update_task_progress, save_result
from app.api.db import Session

@shared_task(bind=True)
def calculate_pi(self, task_id: str, n: int): 
    db = Session()
    
    def progress_callback(progress: float, terms_done: int):
        try:
            update_task_progress(db, task_id, progress, "PROGRESS")
            db.commit()
        except Exception as e:
            db.rollback()
        
        print(f'{{"state":"PROGRESS", "progress":{progress:.5f}, "result":null}}', flush=True)
    
    try: 
        print('{"state":"STARTED", "progress":0.0, "result":null}', flush=True)
        
        result = compute_pi(n, update_callback=progress_callback)
        
        save_result(db, task_id, result)
        db.commit()
        
        print(f'{{"state":"FINISHED", "progress":1.0, "result":"{result[:256]}"}}', flush=True)
        
        return {"state": "FINISHED", "progress": 1.0, "result": str(result)}
        
    except Exception as e:
        db.rollback()
        set_task_failed(db, task_id, str(e))
        db.commit()
        print('{"state":"FAILED", "progress":0.0, "result":null}', flush=True)
        raise e
        
    finally:
        db.close()