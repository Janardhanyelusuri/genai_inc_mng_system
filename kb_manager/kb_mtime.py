import os

def get_last_processed_time(timestamp_file: str) -> float:
    """Return the last processed timestamp stored in a file."""
    if not os.path.exists(timestamp_file):
        return 0.0
    with open(timestamp_file, "r") as f:
        return float(f.read().strip())

def write_last_processed_time(timestamp_file: str, mtime: float) -> None:
    """Write the last modification time to the timestamp file."""
    with open(timestamp_file, "w") as f:
        f.write(str(mtime))

def is_kb_modified(kb_path: str, timestamp_file: str) -> bool:
    """Check whether KB file has been modified since last chunking."""
    if not os.path.exists(kb_path):
        raise FileNotFoundError(f"KB file not found: {kb_path}")
    last_time = get_last_processed_time(timestamp_file)
    current_mtime = os.path.getmtime(kb_path)
    return current_mtime > last_time