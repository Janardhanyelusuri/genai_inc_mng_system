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

# Import business logic modules
from incident_db.query_incidents import (
    get_incident_statistics, 
    get_all_incidents,
    update_incident_status,
    update_incident_solution,
    update_incident_kb_id
)
from kb_manager.enriching_kb import enrich_knowledge_base, get_kb_entries

# Debug current status
debug_kb_status()
initialize_kb_if_missing()
debug_kb_status()

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# ==================== USER ENDPOINTS ====================

@app.get("/", response_class=HTMLResponse)
async def get_home(request: Request):
    """Renders the chat interface"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/chat", response_class=JSONResponse)
async def chat_with_bot(user_text: str = Form(...)):
    """Main chat endpoint"""
    try:
        print(f"\n{'='*50}")
        print(f"[APP] Received user message: '{user_text}'")
        
        # Update chat history
        update_global_chat("user", user_text)
        current_chat = get_global_chat()
        print(f"[APP] Chat history updated. Total messages: {len(current_chat)}")

        # Call main initiation handler
        print(f"[APP] Calling initiation_handler...")
        response = initiation_handler(user_text)
        print(f"[APP] Handler response type: {type(response)}")
        print(f"[APP] Handler response content: {response}")

        # Extract message to display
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

        # Update chat with LLM's reply
        update_global_chat("llm", reply)

        return {"reply": reply}

    except Exception as e:
        print(f"[CHAT ENDPOINT ERROR] {e}")
        import traceback
        traceback.print_exc()
        error_msg = "An error occurred while processing your message."
        update_global_chat("llm", error_msg)
        return {"reply": error_msg}

# ==================== ADMIN ENDPOINTS ====================

@app.get("/admin", response_class=HTMLResponse)
async def get_admin(request: Request):
    """Renders the admin dashboard"""
    return templates.TemplateResponse("admin.html", {"request": request})

@app.get("/api/admin/incidents")
async def admin_get_incidents(status: str = "all"):
    """Get all incidents with optional status filter"""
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
async def admin_update_incident_status(incident_id: str, status: str = Form(...)):
    """Update incident status"""
    success, message = update_incident_status(incident_id, status)
    if not success:
        raise HTTPException(status_code=404, detail=message)
    return {"message": message}

@app.post("/api/admin/incidents/{incident_id}/solution")
async def admin_update_incident_solution(incident_id: str, solution_steps: str = Form(...)):
    """Update solution steps for an incident"""
    success, message = update_incident_solution(incident_id, solution_steps)
    if not success:
        raise HTTPException(status_code=404, detail=message)
    return {"message": message}

@app.post("/api/admin/kb/enrich")
async def admin_enrich_knowledge_base(
    incident_id: str = Form(...),
    use_case: str = Form(...),
    required_info: str = Form(...),
    solution_steps: str = Form(...),
    kb_id: str = Form(None)
):
    """Enrich knowledge base from incident data"""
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
async def admin_get_kb_entries():
    """Get all KB entries"""
    try:
        entries = get_kb_entries()
        return {"kb_entries": entries}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/admin/kb/status")
async def get_kb_status():
    """Get KB file status and info"""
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
async def upload_kb_file(file: UploadFile = File(...)):
    """Upload and replace knowledge base file"""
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