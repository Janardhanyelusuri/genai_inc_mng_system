import json
from datetime import datetime
from llm_handler.llm_utils import llm

def safe_parse_json(response_text: str, default=None):
    if default is None:
        default = {}
    
    # Use the simple extract_json method from llm (like the other project)
    result = llm.extract_json(response_text)
    if result:
        return result
    else:
        print(f"[JSON PARSE] Using default: {default}")
        return default

def json_dumps_safe(data):
    """Serialize data safely to JSON, including datetime objects."""
    def default_serializer(obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return str(obj)
    return json.dumps(data, indent=2, default=default_serializer)