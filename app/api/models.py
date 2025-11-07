from sqlalchemy import Column, String, Float, Integer, DateTime, Text
from sqlalchemy.sql import func 
import uuid
from app.api.db import Base

class PiTask(Base):
    __tablename__ = "pi_tasks"

    id = Column(String, primary_key = True, default = lambda: str(uuid.uuid4()))

    created_at = Column(DateTime(timezone=True), server_default = func.now())

    n = Column(Integer, nullable=False)
    terms_needed = Column(Integer, nullable=True)
    
    state = Column(String, default="Pending") # PENDING, PROGRESS, FINISHED
    
    progress = Column(Float, default=0.0)

    result_preview = Column(Text, nullable=True)
    result_path = Column(Text, nullable=True)

    duration_seconds = Column(Float, nullable=True)
    
    error = Column(Text, nullable=True)
