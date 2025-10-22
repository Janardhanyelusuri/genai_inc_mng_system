import json
import re
import os
import config
from kb_manager.kb_chunking import process_kb

def get_kb_entries():
    """Get all KB entries from knowledge base file"""
    try:
        kb_path = config.KB_FILE
        with open(kb_path, 'r', encoding='utf-8') as f:
            kb_content = f.read()
        
        entries = []
        kb_blocks = kb_content.split('--------------------------------------------------')
        
        for block in kb_blocks:
            if not block.strip():
                continue
                
            kb_id_match = re.search(r'\[KB_ID:\s*(\d+)\]', block)
            use_case_match = re.search(r'Use Case:\s*(.+)', block)
            
            if kb_id_match and use_case_match:
                entries.append({
                    "kb_id": kb_id_match.group(1),
                    "use_case": use_case_match.group(1).strip()
                })
        
        return entries
    except Exception as e:
        raise Exception(f"Error reading KB file: {str(e)}")

def enrich_knowledge_base(incident_id: str, use_case: str, required_info: str, solution_steps: str, kb_id: str = None):
    """Enrich knowledge base with new entry from incident"""
    try:
        # Parse the form data
        try:
            required_info_list = json.loads(required_info)
            solution_steps_list = json.loads(solution_steps)
        except json.JSONDecodeError:
            required_info_list = [req.strip() for req in required_info.split(',')]
            solution_steps_list = [step.strip() for step in solution_steps.split(',')]
        
        # Read current KB file
        kb_path = config.KB_FILE
        with open(kb_path, 'r', encoding='utf-8') as f:
            kb_content = f.read()
        
        # Generate new KB ID if not provided
        if not kb_id:
            existing_ids = re.findall(r'\[KB_ID:\s*(\d+)\]', kb_content)
            next_id = max([int(id) for id in existing_ids]) + 1 if existing_ids else 1
            kb_id = next_id
        
        # Create new KB entry
        new_entry = f"""
--------------------------------------------------
[KB_ID: {kb_id}]
Use Case: {use_case}
Required Info:
{chr(10).join(f'  - {info}' for info in required_info_list)}
Solution Steps:
{chr(10).join(f'  {i+1}. {step}' for i, step in enumerate(solution_steps_list))}
--------------------------------------------------"""
        
        # Append to KB file
        with open(kb_path, 'a', encoding='utf-8') as f:
            f.write(new_entry)
        
        # Reprocess KB to include new entry
        process_kb()
        
        return {
            "success": True,
            "kb_id": kb_id,
            "entry_added": new_entry.strip()
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }