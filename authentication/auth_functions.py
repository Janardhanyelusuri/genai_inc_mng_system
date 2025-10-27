from incident_db.base_model import SessionLocal, Admin, User, hash_password, verify_password
from chat_history.session_handler import create_admin_session, create_user_session, delete_admin_session, delete_user_session, get_admin_session, get_user_session
from fastapi import HTTPException, Request
from typing import Optional, List, Dict

def authenticate_admin(username: str, password: str) -> Optional[str]:
    """Authenticate admin and return session token"""
    db = SessionLocal()
    try:
        admin = db.query(Admin).filter(Admin.username == username).first()
        if admin and verify_password(password, admin.password_hash):
            return create_admin_session(admin.id, admin.username)
        return None
    except Exception as e:
        print(f"Admin authentication error: {e}")
        return None
    finally:
        db.close()

def authenticate_user(username: str, password: str) -> Optional[str]:
    """Authenticate user and return session token"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == username).first()
        if user and verify_password(password, user.password_hash):
            return create_user_session(user.id, user.username)
        return None
    except Exception as e:
        print(f"User authentication error: {e}")
        return None
    finally:
        db.close()

def create_user_account(username: str, password: str) -> bool:
    """Create new user account"""
    db = SessionLocal()
    try:
        # Check if username already exists
        existing_user = db.query(User).filter(User.username == username).first()
        if existing_user:
            return False
        
        # Create new user
        hashed_password = hash_password(password)
        new_user = User(username=username, password_hash=hashed_password)
        db.add(new_user)
        db.commit()
        return True
    except Exception as e:
        print(f"Create user error: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def get_all_users() -> List[Dict]:
    """Get all users"""
    db = SessionLocal()
    try:
        users = db.query(User).all()
        return [
            {
                "id": user.id,
                "username": user.username,
                "created_at": user.created_at.isoformat() if user.created_at else None
            }
            for user in users
        ]
    except Exception as e:
        print(f"Get users error: {e}")
        return []
    finally:
        db.close()

def delete_user_account(user_id: int) -> bool:
    """Permanently delete user account from database"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        # PERMANENTLY delete the user from database
        db.delete(user)
        db.commit()
        return True
    except Exception as e:
        print(f"Delete user error: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def get_admin_from_request(request: Request):
    """Get admin session from request"""
    session_token = request.cookies.get("admin_session")
    if not session_token:
        return None
    return get_admin_session(session_token)

def get_user_from_request(request: Request):
    """Get user session from request"""
    session_token = request.cookies.get("user_session")
    if not session_token:
        return None
    return get_user_session(session_token)

def admin_required(request: Request):
    """Check if admin is authenticated"""
    admin_session = get_admin_from_request(request)
    if not admin_session:
        raise HTTPException(status_code=401, detail="Admin authentication required")
    return admin_session

def user_required(request: Request):
    """Check if user is authenticated"""
    user_session = get_user_from_request(request)
    if not user_session:
        raise HTTPException(status_code=401, detail="User authentication required")
    return user_session