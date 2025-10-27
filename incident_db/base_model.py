from sqlalchemy import (
    create_engine,
    Column,
    String,
    JSON,
    TIMESTAMP,
    Text,
    Integer,
    DateTime
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone
from config import DATABASE_URL
import pytz
import hashlib
import os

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

class Admin(Base):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return hash_password(plain_password) == hashed_password

engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def init_db():
    Base.metadata.create_all(bind=engine)
    # Create default admin if not exists
    create_default_admin()

def create_default_admin():
    db = SessionLocal()
    try:
        # Check if admin table is empty
        admin_count = db.query(Admin).count()
        if admin_count == 0:
            # Create admin from environment variables
            admin_username = os.getenv('DEFAULT_ADMIN_USERNAME', 'admin')
            admin_password = os.getenv('DEFAULT_ADMIN_PASSWORD', 'admin123')
            
            if admin_username and admin_password:
                hashed_password = hash_password(admin_password)
                admin = Admin(username=admin_username, password_hash=hashed_password)
                db.add(admin)
                db.commit()
                print(f"Default admin created: {admin_username}")
    except Exception as e:
        print(f"Error creating default admin: {e}")
        db.rollback()
    finally:
        db.close()

init_db()