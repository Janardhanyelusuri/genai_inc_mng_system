import json
from datetime import datetime
from incident_db.base_model import Incident, SessionLocal
from chat_history.session_handler import (
    get_global_last_field,
    update_global_last_field,
    update_global_chat,
    update_ticket_session,
    update_status_session,
)
from vector_db.vector_search import search_kb_issue_simple
from incident_db.incident_id import generate_incident_id
from llm_handler.llm_utils import llm
from llm_handler.extract_json import safe_parse_json, json_dumps_safe


try:
    from kb_manager.kb_chunking import initialize_kb_if_missing
    print("🔄 Initializing Knowledge Base...")
    initialize_kb_if_missing()
except Exception as e:
    print(f"⚠️ KB initialization skipped: {e}")

def classify_user_text(user_txt: str, chat_history: list) -> dict:
    """
    Classify user input - LLM handles all logic for generic vs specific issues
    """
    try:
        prompt = f"""
You are a professional IT Helpdesk Assistant. 
Your purpose is to either:
1 Raise a new incident (when user reports a SPECIFIC technical problem)
2 Check the status of an existing incident (when user provides an incident ID)

Now analyze the following:
User message: "{user_txt}"
Chat history: {json_dumps_safe(chat_history)}
last_field: "{get_global_last_field()}"

CRITICAL CLASSIFICATION RULES:

**When to use "ticket" type:**
- User describes a SPECIFIC technical issue with details independent on 
- Examples: "my laptop won't turn on", "outlook gives error 0x800", "can't connect to wifi", "password reset not working"
- The issue has enough detail to start a support ticket

**When to use "none" type and ask for specifics:**
- User expresses intent but no specific issue: "I want to raise an incident", "I need help", "report a problem" "response for closed incident"
- User is too vague: "something is wrong", "I have an issue", "computer problem"
- User asks generic questions about raising tickets without specifics
- when conversation continuing about past incident or revious incident
- when giving responses for the past incident must keep none(okay,clarification,querying)

**When to use "inc-status" type:**
- User provides an incident ID: "check status of INC123", "what's the status of my ticket?"
- User asks about ticket status AND has provided ID in chat history

**For greetings and general conversation:**
- Always include your purpose in the response
- Be friendly and welcoming but clear about your role
- Examples: 
  "Hi there! I'm your IT Helpdesk Assistant. I can help you report technical issues or check ticket status. What can I assist you with today?"
  "Hello! I specialize in IT support. You can tell me about a specific technical problem, or I can check your ticket status if you have an incident ID."

**Response guidelines:**
- For generic "I want to raise incident" → Ask for specific details politely
- For greetings → Welcome + state purpose
- For status checks without ID → Ask for incident ID
- Always maintain professional, helpful tone

Analyze the user message carefully and decide:

Return strictly JSON:
{{
  "type": "ticket" / "inc-status" / "none",
  "last_field": "<appropriate response>"
}}
"""
        response = llm.invoke(prompt)
        result = safe_parse_json(response, default={
            "type": "none",
            "last_field": "Hello! I'm your IT Helpdesk Assistant. I can help you report technical issues or check ticket status. How can I assist you today?"
        })
        
        return result

    except Exception as e:
        print(f"[LLM Classification Error] {e}")
        return {
            "type": "none", 
            "last_field": "Hello! I'm your IT Helpdesk Assistant. I can help you with technical issues or check ticket status. How can I assist you?"
        }


def route_user_text(user_txt: str):
    db = SessionLocal()
    try:
        from chat_history.session_handler import get_global_chat
        chat_history = get_global_chat()

        classification = classify_user_text(user_txt, chat_history)
        req_type = classification.get("type")
        last_field = classification.get("last_field", "none")
        inc_id = generate_incident_id()

        print(f"[ROUTE] Classification: {req_type} - {last_field}")

        if req_type == "none":
            if last_field and last_field.lower() != "none":
                update_global_last_field(last_field)
                update_global_chat("llm", last_field)
                return {"last_field": last_field}
            else:
                default_msg = "Hello! I'm your IT Helpdesk Assistant. I can help you raise a new IT issue or check your existing incident status. Please tell me what specific issue you're facing or if you'd like to check a ticket status."
                update_global_last_field(default_msg)
                update_global_chat("llm", default_msg)
                return {"last_field": default_msg}
        elif req_type == "ticket":
    
            kb_data = search_kb_issue_simple(user_txt) or {}
            print(f"[ROUTE] Creating ticket for specific issue: {user_txt}")
            print(f"[ROUTE] KB Data: {kb_data}")
            
          
            solution_steps = kb_data.get("solution_steps", [])
            solution_steps_str = "\n".join(solution_steps) if solution_steps else None
            
            required_info_list = kb_data.get("required_info", [])
            
           
            additional_info_dict = {}
            for field in required_info_list:
                additional_info_dict[field] = ""  
            
         
            if not additional_info_dict:
                additional_info_dict = {
                    "Issue Description": "",
                    "System Information": "",
                    "Error Details": ""
                }
            
            incident = Incident(
                incident_id=inc_id,
                user_demand=user_txt,
                additional_info=additional_info_dict,  
                status="Pending Info",
                kb_id=kb_data.get("kb_id"),
                solution_steps=solution_steps_str
              
            )
            db.add(incident)
            db.commit()

            update_ticket_session(
                ticket_id=inc_id,
                user_demand=user_txt,
                context=additional_info_dict,  
                status="Pending Info",
            )
            
            from llm_handler.handler import initiation_handler
            return initiation_handler(user_txt=user_txt)

        elif req_type == "inc-status":
            incidents = db.query(Incident).all()
            query_variable = [
                {"incident_id": i.incident_id, "status": i.status, "user_demand":i.user_demand, "collected_info":i.additional_info, "solution_steps":i.solution_steps} for i in incidents
            ]
            
            print(f"[ROUTE] Checking status for incidents: {len(incidents)} found")
            
            update_status_session(
                inc_status_id=inc_id,
                user_demand=user_txt,
                query_info={"incidents": query_variable},
                status="Pending",
            )
            
            from llm_handler.handler import initiation_handler
            return initiation_handler(user_txt=user_txt)

        else:
            fallback_msg = "I'm here to help with IT support issues. You can report a specific technical problem or check your ticket status. How can I assist you?"
            update_global_last_field(fallback_msg)
            update_global_chat("llm", fallback_msg)
            return {"last_field": fallback_msg}

    except Exception as e:
        print(f"[ROUTING ERROR] {e}")
        return {"error": str(e)}
    finally:
        db.close()