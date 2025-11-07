from celery import Celery 
import os 

BROKER = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/0")

app = Celery("pi_tasks", broker= BROKER, backend=RESULT_BACKEND, include=["app.worker.tasks"],)

