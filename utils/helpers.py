from datetime import datetime
import uuid

def generate_id():
    return str(uuid.uuid4())

def current_timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")