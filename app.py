import sys
import warnings
warnings.filterwarnings('ignore')
# Suppress OpenTelemetry StopIteration error
import os
os.environ["PYTHONWARNINGS"] = "ignore"
from fastapi import FastAPI, Request, Form, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from chat_history.session_handler import update_global_chat, get_global_chat
from llm_handler.handler import initiation_handler
from kb_manager.kb_chunking import debug_kb_status, initialize_kb_if_missing, process_kb
import shutil
import os
import config

from incident_db.query_incidents import (
    get_incident_statistics, 
    get_all_incidents,
    update_incident_status,
    update_incident_solution,
    update_incident_kb_id
)
from kb_manager.enriching_kb import enrich_knowledge_base, get_kb_entries

# Import authentication functions
from authentication.auth_functions import (
    authenticate_admin, authenticate_user, create_user_account,
    admin_required, user_required, get_admin_from_request, get_user_from_request,
    get_all_users, delete_user_account
)
from chat_history.session_handler import delete_admin_session, delete_user_session
from fastapi.responses import RedirectResponse
from fastapi import Cookie, Response

debug_kb_status()
initialize_kb_if_missing()
debug_kb_status()

app = FastAPI()
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def get_home(request: Request):
    """Renders the chat interface or login page"""
    user_session = get_user_from_request(request)
    if not user_session:
        return templates.TemplateResponse("login.html", {"request": request})
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/admin", response_class=HTMLResponse)
async def get_admin(request: Request):
    """Renders the admin dashboard or login page"""
    admin_session = get_admin_from_request(request)
    if not admin_session:
        return templates.TemplateResponse("login.html", {"request": request})
    return templates.TemplateResponse("admin.html", {"request": request})

# Authentication endpoints
@app.post("/auth/admin/login")
async def admin_login(response: Response, request: Request):
    """Admin login endpoint"""
    try:
        form_data = await request.json()
        username = form_data.get('username')
        password = form_data.get('password')
        
        if not username or not password:
            raise HTTPException(status_code=400, detail="Username and password required")
        
        session_token = authenticate_admin(username, password)
        if not session_token:
            raise HTTPException(status_code=401, detail="Check your credentials")
        
        response.set_cookie(key="admin_session", value=session_token, httponly=True, max_age=7200)  # 2 hours
        return {"detail": "Admin login successful"}
    except Exception as e:
        print(f"Admin login error: {e}")
        raise HTTPException(status_code=401, detail="Check your credentials")

@app.post("/auth/user/login")
async def user_login(response: Response, request: Request):
    """User login endpoint"""
    try:
        form_data = await request.json()
        username = form_data.get('username')
        password = form_data.get('password')
        
        if not username or not password:
            raise HTTPException(status_code=400, detail="Username and password required")
        
        session_token = authenticate_user(username, password)
        if not session_token:
            raise HTTPException(status_code=401, detail="Check your credentials")
        
        response.set_cookie(key="user_session", value=session_token, httponly=True, max_age=7200)  # 2 hours
        return {"detail": "User login successful"}
    except Exception as e:
        print(f"User login error: {e}")
        raise HTTPException(status_code=401, detail="Check your credentials")

@app.post("/auth/admin/user/create")
async def admin_create_user(request: Request):
    """Create new user account (admin only)"""
    admin_session = admin_required(request)
    try:
        form_data = await request.json()
        username = form_data.get('username')
        password = form_data.get('password')
        
        if not username or not password:
            raise HTTPException(status_code=400, detail="Username and password required")
        
        success = create_user_account(username, password)
        if not success:
            raise HTTPException(status_code=400, detail="Username already exists")
        return {"detail": "User account created successfully"}
    except Exception as e:
        print(f"Create user error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/auth/admin/users")
async def admin_get_users(request: Request):
    """Get all users (admin only)"""
    admin_session = admin_required(request)
    try:
        users = get_all_users()
        return {"users": users}
    except Exception as e:
        print(f"Get users error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/auth/admin/users/{user_id}")
async def admin_delete_user(request: Request, user_id: int):
    """Delete user account (admin only)"""
    admin_session = admin_required(request)
    try:
        success = delete_user_account(user_id)
        if not success:
            raise HTTPException(status_code=404, detail="User not found")
        return {"detail": "User deleted successfully"}
    except Exception as e:
        print(f"Delete user error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/admin/logout")
async def admin_logout(response: Response, admin_session: str = Cookie(None)):
    """Admin logout endpoint"""
    if admin_session:
        delete_admin_session(admin_session)
    response.delete_cookie("admin_session")
    return {"detail": "Admin logout successful"}

@app.post("/auth/user/logout")
async def user_logout(response: Response, user_session: str = Cookie(None)):
    """User logout endpoint"""
    if user_session:
        delete_user_session(user_session)
    response.delete_cookie("user_session")
    return {"detail": "User logout successful"}

@app.post("/chat", response_class=JSONResponse)
async def chat_with_bot(request: Request, user_text: str = Form(...)):
    """Main chat endpoint - requires user authentication"""
    user_session = user_required(request)
    try:
        print(f"\n{'='*50}")
        print(f"[APP] Received user message: '{user_text}'")
        
        update_global_chat("user", user_text)
        current_chat = get_global_chat()
        print(f"[APP] Chat history updated. Total messages: {len(current_chat)}")

        print(f"[APP] Calling initiation_handler...")
        response = initiation_handler(user_text)
        print(f"[APP] Handler response type: {type(response)}")
        print(f"[APP] Handler response content: {response}")

        if isinstance(response, dict):
            if "last_field" in response:
                reply = response["last_field"]
                print(f"[APP] Using last_field: '{reply}'")
            elif "error" in response:
                reply = f"Error: {response['error']}"
                print(f"[APP] Error in response: {reply}")
            else:
                reply = "Sorry, I didn't get a proper response."
                print(f"[APP] No last_field found. Available keys: {list(response.keys())}")
        else:
            reply = f"Unexpected response type: {type(response)}"
            print(f"[APP] Unexpected response type: {type(response)}")

        print(f"[APP] Final reply to user: '{reply}'")

        return {"reply": reply}

    except Exception as e:
        print(f"[CHAT ENDPOINT ERROR] {e}")
        import traceback
        traceback.print_exc()
        error_msg = "An error occurred while processing your message."
        update_global_chat("llm", error_msg)
        return {"reply": error_msg}

@app.post("/auth/user/clear-chat")
async def clear_user_chat(request: Request):
    """Clear user chat history - requires user authentication"""
    user_session = user_required(request)
    try:
        # Clear the global chat history
        from chat_history.session_handler import global_memory
        global_memory["chat_history"] = []
        global_memory["last_field"] = "none"
        
        return {"detail": "Chat history cleared successfully"}
    except Exception as e:
        print(f"Clear chat error: {e}")
        raise HTTPException(status_code=500, detail="Error clearing chat history")
    
# ==================== ADMIN ENDPOINTS ====================

@app.get("/api/admin/incidents")
async def admin_get_incidents(request: Request, status: str = "all"):
    """Get all incidents with optional status filter - requires admin authentication"""
    admin_session = admin_required(request)
    try:
        statistics = get_incident_statistics()
        incidents = get_all_incidents(status)
        
        return {
            "statistics": statistics,
            "total_incidents": len(incidents),
            "incidents": incidents,
            "current_filter": status
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/admin/incidents/{incident_id}/status")
async def admin_update_incident_status(request: Request, incident_id: str, status: str = Form(...)):
    """Update incident status - requires admin authentication"""
    admin_session = admin_required(request)
    success, message = update_incident_status(incident_id, status)
    if not success:
        raise HTTPException(status_code=404, detail=message)
    return {"message": message}

@app.post("/api/admin/incidents/{incident_id}/solution")
async def admin_update_incident_solution(request: Request, incident_id: str, solution_steps: str = Form(...)):
    """Update solution steps for an incident - requires admin authentication"""
    admin_session = admin_required(request)
    success, message = update_incident_solution(incident_id, solution_steps)
    if not success:
        raise HTTPException(status_code=404, detail=message)
    return {"message": message}

@app.post("/api/admin/kb/enrich")
async def admin_enrich_knowledge_base(
    request: Request,
    incident_id: str = Form(...),
    use_case: str = Form(...),
    required_info: str = Form(...),
    solution_steps: str = Form(...),
    kb_id: str = Form(None)
):
    """Enrich knowledge base from incident data - requires admin authentication"""
    admin_session = admin_required(request)
    result = enrich_knowledge_base(incident_id, use_case, required_info, solution_steps, kb_id)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["error"])
    
    # Update incident with KB ID
    success, message = update_incident_kb_id(incident_id, result["kb_id"])
    if not success:
        raise HTTPException(status_code=500, detail=message)
    
    return {
        "message": "Knowledge base enriched successfully",
        "kb_id": result["kb_id"]
    }

@app.get("/api/admin/kb/entries")
async def admin_get_kb_entries(request: Request):
    """Get all KB entries - requires admin authentication"""
    admin_session = admin_required(request)
    try:
        entries = get_kb_entries()
        return {"kb_entries": entries}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/admin/kb/status")
async def get_kb_status(request: Request):
    """Get KB file status and info - requires admin authentication"""
    admin_session = admin_required(request)
    try:
        kb_path = config.KB_FILE
        exists = os.path.exists(kb_path)
        
        info = {
            "exists": exists,
            "file_path": kb_path,
            "file_size": os.path.getsize(kb_path) if exists else 0,
            "last_modified": os.path.getmtime(kb_path) if exists else None
        }
        
        return info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/admin/kb/upload")
async def upload_kb_file(request: Request, file: UploadFile = File(...)):
    """Upload and replace knowledge base file - requires admin authentication"""
    admin_session = admin_required(request)
    try:
        kb_path = config.KB_FILE
        
        # Validate file type
        if not file.filename.endswith('.txt'):
            raise HTTPException(status_code=400, detail="Only .txt files are allowed")
        
        # Create backup of existing file
        if os.path.exists(kb_path):
            backup_path = f"{kb_path}.backup"
            shutil.copy2(kb_path, backup_path)
        
        # Save the uploaded file
        with open(kb_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Reprocess the KB
        process_kb()
        
        return {"message": "Knowledge base file uploaded and processed successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await file.close()

@app.get("/health")
def health():
    return {"status": "ok"}