import time

def now_ms():
    """Get current timestamp in milliseconds"""
    return int(time.time() * 1000)

def parse_window_str(window_str: str) -> int:
    """Parse window string like '5m', '1h', '30s' to seconds"""
    if window_str.endswith('s'):
        return int(window_str[:-1])
    elif window_str.endswith('m'):
        return int(window_str[:-1]) * 60
    elif window_str.endswith('h'):
        return int(window_str[:-1]) * 3600
    elif window_str.endswith('d'):
        return int(window_str[:-1]) * 86400
    else:
        # assume seconds if no unit
        return int(window_str)