from datetime import datetime, timedelta
import secrets

global_memory = {
    "chat_history": [], 
    "last_field": "none" 
}

ticket_sessions = {}
status_sessions = {}

# Authentication sessions
admin_sessions = {}
user_sessions = {}

def update_global_chat(role: str, message: str):
    """
    Append a message to the global chat history.
    """
    entry = {"role": role, "message": message, "timestamp": datetime.utcnow()}
    global_memory["chat_history"].append(entry)
    return global_memory

def get_global_chat():
    """
    Return global chat history.
    """
    return global_memory["chat_history"]

def update_global_last_field(value):
    """
    Update the global last_field value.
    """
    global_memory["last_field"] = value
    return global_memory

def get_global_last_field():
    """
    Get the last_field value.
    """
    return global_memory["last_field"]

def get_ticket_session(ticket_id: str) -> dict:
    """
    Retrieve or create memory for a specific ticket.
    """
    if ticket_id not in ticket_sessions:
        ticket_sessions[ticket_id] = {
            "ticket_id": ticket_id,
            "created_at": datetime.utcnow(),
            "context": {}, 
            "collected_info": {},  
            "status": None,
            "user_demand": None  
        }
    return ticket_sessions[ticket_id]

def update_ticket_session(ticket_id: str, user_demand=None, context=None, collected_info=None, status=None):
    """
    Update ticket data independently (no chat or last_field).
    """
    session = get_ticket_session(ticket_id)
    if context:
        session["context"].update(context)
    if collected_info:
        session["collected_info"].update(collected_info)
    if status:
        session["status"] = status
    if user_demand:
        session["user_demand"] = user_demand
    ticket_sessions[ticket_id] = session
    return session

def get_status_session(inc_status_id: str) -> dict:
    """
    Retrieve or create memory for a specific incident status.
    """
    if inc_status_id not in status_sessions:
        status_sessions[inc_status_id] = {
            "inc_status_id": inc_status_id,
            "created_at": datetime.utcnow(),
            "query_info": {},
            "status": None,
            "user_demand": None  
        }
    return status_sessions[inc_status_id]

def update_status_session(inc_status_id: str, user_demand=None, query_info=None, status=None):
    """
    Update incident status data independently (no chat or last_field).
    """
    session = get_status_session(inc_status_id)
    if query_info:
        session["query_info"].update(query_info)
    if status:
        session["status"] = status
    if user_demand:
        session["user_demand"] = user_demand
    status_sessions[inc_status_id] = session
    return session

# Authentication session functions
def create_admin_session(admin_id: int, username: str) -> str:
    """Create admin session and return session token"""
    session_token = secrets.token_urlsafe(32)
    expiry_time = datetime.utcnow() + timedelta(hours=2)  # 2 hour session
    
    admin_sessions[session_token] = {
        "admin_id": admin_id,
        "username": username,
        "created_at": datetime.utcnow(),
        "expires_at": expiry_time
    }
    
    return session_token

def create_user_session(user_id: int, username: str) -> str:
    """Create user session and return session token"""
    session_token = secrets.token_urlsafe(32)
    expiry_time = datetime.utcnow() + timedelta(hours=2)  # 2 hour session
    
    user_sessions[session_token] = {
        "user_id": user_id,
        "username": username,
        "created_at": datetime.utcnow(),
        "expires_at": expiry_time
    }
    
    return session_token

def get_admin_session(session_token: str):
    """Get admin session if valid"""
    if session_token not in admin_sessions:
        return None
    
    session = admin_sessions[session_token]
    if datetime.utcnow() > session["expires_at"]:
        # Session expired
        del admin_sessions[session_token]
        return None
    
    return session

def get_user_session(session_token: str):
    """Get user session if valid"""
    if session_token not in user_sessions:
        return None
    
    session = user_sessions[session_token]
    if datetime.utcnow() > session["expires_at"]:
        # Session expired
        del user_sessions[session_token]
        return None
    
    return session

def delete_admin_session(session_token: str):
    """Delete admin session"""
    if session_token in admin_sessions:
        del admin_sessions[session_token]

def delete_user_session(session_token: str):
    """Delete user session"""
    if session_token in user_sessions:
        del user_sessions[session_token]

def cleanup_expired_sessions():
    """Clean up expired sessions"""
    current_time = datetime.utcnow()
    
    # Clean admin sessions
    expired_admin_sessions = [
        token for token, session in admin_sessions.items() 
        if current_time > session["expires_at"]
    ]
    for token in expired_admin_sessions:
        del admin_sessions[token]
    
    # Clean user sessions
    expired_user_sessions = [
        token for token, session in user_sessions.items() 
        if current_time > session["expires_at"]
    ]
    for token in expired_user_sessions:
        del user_sessions[token]