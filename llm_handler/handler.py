import json
from incident_db.base_model import Incident, SessionLocal
from chat_history.session_handler import (
    get_global_last_field,
    update_global_last_field,
    update_global_chat,
    ticket_sessions,
    status_sessions,
    update_ticket_session,
    update_status_session,
    get_global_chat,
)

from llm_handler.llm_utils import llm
from llm_handler.routing import route_user_text
from llm_handler.extract_json import safe_parse_json, json_dumps_safe


def initiation_handler(user_txt: str):

    try:
     
        if ticket_sessions:
            latest_ticket_id = list(ticket_sessions.keys())[-1]
            session = ticket_sessions[latest_ticket_id]
            return ticket_handler(session=session, user_txt=user_txt)

   
        elif status_sessions:
            latest_status_id = list(status_sessions.keys())[-1]
            session = status_sessions[latest_status_id]
           
            query_variable = session.get("query_info", {}).get("incidents", [])
            return status_handler(
                last_field=get_global_last_field(),
                query_variable=query_variable,
                session=session,
                user_txt=user_txt,
            )

      
        else:
            return route_user_text(user_txt)

    except Exception as e:
        print(f"[INITIATION HANDLER ERROR] {e}")
        return {"error": str(e)}


def ticket_handler(session: dict, user_txt: str):
    try:
        ticket_id = session["ticket_id"]
        context = session.get("context", {})
        collected_info = session.get("collected_info", {})
        status = session.get("status", "Pending Info")
        user_demand = session.get("user_demand", "")
        last_field = get_global_last_field()
        chat_history = get_global_chat()

        prompt = f"""
You are a professional IT Helpdesk Assistant helping raise or update a support ticket.

Ticket ID: {ticket_id}
User Request: {user_demand}
Status: {status}
Required Info: {json_dumps_safe(context)}
Collected Info: {json_dumps_safe(collected_info)}
User just said: "{user_txt}"
Last Field: "{last_field}"
Chat History: {json_dumps_safe(chat_history)}

Instructions:
1. If any required information is missing, ask ONE clear question politely at a time.
2. Update the collected_info with user's response if it matches a required field or user tells the info is correct.
3. If the user response is irrelevant, repeat the question politely with telling why its not relavent do NOT update anything in collected info look into chat history to understand intent.

4. **LOOP DETECTION**: If the user provides the same irrelevant response 2+ times in chat history:
   - Stop repeating the same question
   - Ask if they need help understanding the question or want to report a different issue
   - Consider suggesting to start over if communication is failing

5. If the user wants to start over, quit, clear, or raise a new incident:
   - Ask: "Would you like to keep the current ticket data or ignore it and start fresh?"
   - Include "action" in JSON: "none"/"keep"/"ignore"
   - "keep": means you are storing the data but ending the current ticket
   - "ignore": ignoring the data and ending the current ticket
   
6. Always analyze chat history to maintain context; never invent facts beyond the chat.
7. when all the information is collected respond telling userdemand, incident id and status 
   
Respond strictly in JSON:
{{
  "last_field": "<question or final confirmation>",
  "status": "<Pending Info/Open>",
  "action": "<none/keep/ignore>",
  "collected_info": {{
     "<field>": "<user_answer>"
  }}
}}"""

        response_text = llm.invoke(prompt)
        data = safe_parse_json(response_text, default={
            "last_field": "Sorry, I couldn't understand that. Could you please rephrase?",
            "status": status,
            "action": "none",
            "collected_info": {}
        })

        action = data.get("action", "none")
        new_status = data.get("status", status)
        new_collected = data.get("collected_info", {})

        db = SessionLocal()
        try:
           
            if action in ("none", "ask_user"):
                incident = db.query(Incident).filter_by(incident_id=ticket_id).first()
                if incident:
                    incident.status = new_status
                    incident.additional_info = {**collected_info, **new_collected}
                    db.commit()

                update_ticket_session(
                    ticket_id=ticket_id,
                    collected_info=new_collected,
                    status=new_status,
                    user_demand=user_demand,
                    context=context
                )
                if new_status == "Open":
                    del ticket_sessions[ticket_id]

                update_global_last_field(data.get("last_field"))
                update_global_chat("llm", data.get("last_field"))

                return {"last_field": data.get("last_field")}

            elif action == "keep":
                if ticket_id in ticket_sessions:
                    del ticket_sessions[ticket_id]
                
                
                end_message = data.get("last_field") or "I've kept your previous ticket. How can I help you with a new issue?"
                update_global_last_field(end_message)
                update_global_chat("llm", end_message)
                
              
                return {"last_field": end_message, "status": "session_ended", "action": "keep_completed"}

           
            elif action == "ignore":
                db.query(Incident).filter_by(incident_id=ticket_id).delete()
                db.commit()
                if ticket_id in ticket_sessions:
                    del ticket_sessions[ticket_id]
                
                 
                end_message = data.get("last_field") or "I've deleted the previous ticket. What would you like to do next?"
                update_global_last_field(end_message)
                update_global_chat("llm", end_message)
                
                return {"last_field": end_message}

            else:  
                incident = db.query(Incident).filter_by(incident_id=ticket_id).first()
                if incident:
                    incident.status = new_status
                    incident.additional_info = {**collected_info, **new_collected}
                    db.commit()
                update_ticket_session(ticket_id=ticket_id, collected_info=new_collected, status=new_status)
                update_global_last_field(data.get("last_field"))
                update_global_chat("llm", data.get("last_field"))
                return {"last_field": data.get("last_field")}

        finally:
            db.close()

    except Exception as e:
        print(f"[TICKET HANDLER ERROR] {e}")
        return {"error": str(e)}


def status_handler(last_field: str, query_variable: list, session: dict, user_txt: str):
    try:
        chat_history = get_global_chat()
        last_field = get_global_last_field()
        query_variable = session.get("query_info", {}).get("incidents", [])
        prompt = f"""
You are a professional IT support assistant. 
Your role is to check the incident (ticket) status based on user input.

Chat history: {json_dumps_safe(chat_history)}

Last field: {last_field}

Available incidents: {query_variable}

Follow these strict rules:
1. Understand the user's request: "{user_txt}".
2. Use the list of available incidents: {query_variable}.
3. If the user provides a valid incident ID that exists in the list, respond politely with its user_demand,status,collected_info and solution_steps of the incident in the available incidents with user_demand in a proper format.
4. If the response is unclear or irrelevant, repeat the last_field question politely ,and tell why its not relavent.
5. If the user wants to start over, quit, clear, or raise a new incident:
   - Ask: "Would you like to continue the query or quit and start new one?"
   - Include "action" in JSON: "continue"/"quit"
6. Maintain context using last_field and chat_history; never invent facts beyond the chat.
7. Be concise, friendly, and professional.
8. If the user provides an incomplete incident ID (missing digits)ask the user to provide the complete ID.
11. If no incidents match, inform the user that the incident ID was not found.


Return strictly JSON:
{{
  "status": "<Pending/Open>",
  "last_field": "<response to user>",
  "action": "<none/continue/quit>"
}}
"""

        response_text = llm.invoke(prompt)
        result = safe_parse_json(response_text, default={
            "status": "Pending",
            "last_field": "Sorry, I couldn't process that. Could you please repeat your ticket ID?",
            "action": "none"
        })

        status_value = result.get("status", "Pending")
        last_field_value = result.get("last_field", last_field)
        action = result.get("action", "none")

        db = SessionLocal()
        try:
            if action in ("none", "continue"):
                update_status_session(
                    inc_status_id=session["inc_status_id"],
                    status=status_value,
                    user_demand=session.get("user_demand"),
                    query_info=session.get("query_info"),
                )
                if status_value == "Open":
                    del status_sessions[session["inc_status_id"]]
                update_global_last_field(last_field_value)
                update_global_chat("llm", last_field_value)
                return {"last_field": last_field_value}

            elif action == "quit":
                if session.get("inc_status_id") in status_sessions:
                    del status_sessions[session.get("inc_status_id")]
                
                
                end_message = result.get("last_field") or "I've ended the status check. How can I help you?"
                update_global_last_field(end_message)
                update_global_chat("llm", end_message)
                
                return {"last_field": end_message}

            else:  # fallback
                update_status_session(
                    inc_status_id=session["inc_status_id"],
                    status=status_value,
                    user_demand=session.get("user_demand"),
                    query_info=session.get("query_info"),
                )
                update_global_last_field(last_field_value)
                update_global_chat("llm", last_field_value)
                return {"last_field": last_field_value}

        finally:
            db.close()

    except Exception as e:
        print(f"[STATUS HANDLER ERROR] {e}")
        error_message = "Sorry, something went wrong while checking your ticket status."
        update_global_chat("llm", error_message)
        update_global_last_field(error_message)
        return {"status": "Pending", "last_field": error_message}