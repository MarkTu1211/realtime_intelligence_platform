import time

def now_ms():
    """Get current timestamp in milliseconds"""
    return int(time.time() * 1000)

def now_sec():
    """Get current timestamp in seconds"""
    return int(time.time())

def parse_window_to_seconds(window_str: str) -> int:
    """Parse window string like '5m', '1h', '24h' to seconds"""
    if window_str.endswith('m'):
        return int(window_str[:-1]) * 60
    elif window_str.endswith('h'):
        return int(window_str[:-1]) * 3600
    elif window_str.endswith('s'):
        return int(window_str[:-1])
    else:
        # Default to minutes
        return int(window_str) * 60