# TODO: Implement your data models here
# Consider what data structures you'll need for:
# - Storing URL mappings
# - Tracking click counts
# - Managing URL metadata

import threading
from datetime import datetime, timezone

# This dictionary acts as our in-memory database.
url_mappings = {}

# This lock is crucial to handle concurrent requests safely.
storage_lock = threading.Lock()

def add_url(short_code, data):
    """Stores a new URL mapping in a thread-safe way."""
    with storage_lock:
        url_mappings[short_code] = {
            "original_url": data["url"],
            "clicks": 0,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

def get_url_and_increment_clicks(short_code):
    """Retrieves a URL and safely increments its click count."""
    with storage_lock:
        if short_code in url_mappings:
            url_mappings[short_code]["clicks"] += 1
            return url_mappings[short_code]["original_url"]
        return None

def get_stats(short_code):
    """Retrieves the analytics for a given short code."""
    with storage_lock:
        return url_mappings.get(short_code)