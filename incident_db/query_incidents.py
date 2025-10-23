from sqlalchemy import func, desc
from incident_db.base_model import Incident, SessionLocal
import json

def get_incident_statistics():
    """Get incident statistics by status"""
    db = SessionLocal()
    try:
        stats = db.query(
            Incident.status,
            func.count(Incident.incident_id).label('count')
        ).group_by(Incident.status).all()
        return {status: count for status, count in stats}
    finally:
        db.close()

def get_all_incidents(status_filter: str = None):
    """Get all incidents with details, optionally filtered by status"""
    db = SessionLocal()
    try:
        query = db.query(Incident)
        
        # Apply status filter if provided
        if status_filter and status_filter != "all":
            query = query.filter(Incident.status == status_filter)
        
        # Sort by creation date (newest first)
        incidents = query.order_by(desc(Incident.created_on)).all()
        
        incidents_data = []
        for incident in incidents:
            incidents_data.append({
                "incident_id": incident.incident_id,
                "user_demand": incident.user_demand,
                "status": incident.status,
                "additional_info": incident.additional_info or {},
                "solution_steps": incident.solution_steps,
                "kb_id": incident.kb_id,
                "created_on": incident.created_on.isoformat() if incident.created_on else None,
                "updated_on": incident.updated_on.isoformat() if incident.updated_on else None,
                "last_asked_field": incident.last_asked_field
            })
        
        return incidents_data
    finally:
        db.close()

def update_incident_status(incident_id: str, status: str):
    """Update incident status"""
    db = SessionLocal()
    try:
        incident = db.query(Incident).filter_by(incident_id=incident_id).first()
        if not incident:
            return False, "Incident not found"
        
        incident.status = status
        db.commit()
        return True, f"Incident {incident_id} status updated to {status}"
    except Exception as e:
        db.rollback()
        return False, str(e)
    finally:
        db.close()

def update_incident_solution(incident_id: str, solution_steps: str):
    """Update solution steps for an incident"""
    db = SessionLocal()
    try:
        incident = db.query(Incident).filter_by(incident_id=incident_id).first()
        if not incident:
            return False, "Incident not found"
        
        incident.solution_steps = solution_steps
        db.commit()
        return True, f"Solution steps updated for incident {incident_id}"
    except Exception as e:
        db.rollback()
        return False, str(e)
    finally:
        db.close()

def update_incident_kb_id(incident_id: str, kb_id: int):
    """Update KB ID for an incident"""
    db = SessionLocal()
    try:
        incident = db.query(Incident).filter_by(incident_id=incident_id).first()
        if not incident:
            return False, "Incident not found"
        
        incident.kb_id = kb_id
        db.commit()
        return True, f"KB ID updated for incident {incident_id}"
    except Exception as e:
        db.rollback()
        return False, str(e)
    finally:
        db.close()