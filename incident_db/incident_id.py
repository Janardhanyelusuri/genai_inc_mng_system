import datetime
import random
import time

def generate_incident_id():
    """
    Generate unique incident ID with timestamp and random component to avoid duplicates
    """
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    random_suffix = random.randint(100, 999) 
    print(timestamp)
    return f"INC{timestamp}{random_suffix}"
generate_incident_id()