from sqlalchemy import (
    create_engine,
    Column,
    String,
    JSON,
    TIMESTAMP,
    Text,
    Integer
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone
from config import DATABASE_URL
import pytz

Base = declarative_base()

class Incident(Base):
    __tablename__ = "incidents2"

    incident_id = Column(String, primary_key=True, index=True)
    user_demand = Column(Text, nullable=True)
    additional_info = Column(JSON, default={})
    status = Column(String, default="Pending Info")  
    kb_id = Column(Integer, nullable=True)
    solution_steps = Column(Text, nullable=True)
    last_asked_field = Column(String, nullable=True)  
    created_on = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(pytz.timezone('Asia/Kolkata')))
    updated_on = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(pytz.timezone('Asia/Kolkata')), 
                       onupdate=lambda: datetime.now(pytz.timezone('Asia/Kolkata')))

engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def init_db():
    Base.metadata.create_all(bind=engine)

init_db()