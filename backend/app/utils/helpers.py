"""
Helper utilities for LUMINA.
"""

import base64
import hashlib
import json
import logging
from datetime import datetime
from typing import Any, Dict

logger = logging.getLogger(__name__)


def base64_encode(data: bytes) -> str:
    """Encode bytes to base64 string."""
    return base64.b64encode(data).decode("utf-8")


def base64_decode(data: str) -> bytes:
    """Decode base64 string to bytes."""
    return base64.b64decode(data.encode("utf-8"))


def generate_id() -> str:
    """Generate a unique ID."""
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    random = hashlib.md5(str(datetime.utcnow().timestamp()).encode()).hexdigest()[:8]
    return f"{timestamp}-{random}"


def safe_json_dumps(obj: Any, **kwargs) -> str:
    """Safely serialize object to JSON."""
    try:
        return json.dumps(obj, default=str, **kwargs)
    except Exception as e:
        logger.error("JSON serialization failed", extra={"error": str(e)})
        return "{}"


def truncate_string(s: str, max_length: int = 100) -> str:
    """Truncate string with ellipsis if too long."""
    if len(s) <= max_length:
        return s
    return s[:max_length - 3] + "..."


def calculate_checksum(data: bytes) -> str:
    """Calculate SHA256 checksum of data."""
    return hashlib.sha256(data).hexdigest()


def format_timestamp(dt: datetime) -> str:
    """Format datetime as ISO 8601."""
    return dt.isoformat() + "Z"


def deep_merge(dict1: Dict, dict2: Dict) -> Dict:
    """
    Deep merge two dictionaries.
    
    Args:
        dict1: Base dictionary
        dict2: Dictionary to merge into base
        
    Returns:
        Merged dictionary
    """
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    
    return result
