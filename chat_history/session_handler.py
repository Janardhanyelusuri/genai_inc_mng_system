from datetime import datetime


global_memory = {
    "chat_history": [], 
    "last_field": "none" 
}

ticket_sessions = {}
status_sessions = {}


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