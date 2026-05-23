import datetime
import uuid
import random

def generate_tracking_id():
    """Generates a highly readable, standardized tracking ID.
    Format: COMP-[YYYYMMDD]-[4 Random Hex Characters] (e.g. COMP-20260520-F8D2)
    """
    now = datetime.datetime.now()
    date_str = now.strftime("%Y%m%d")
    random_hex = ''.join(random.choices('0123456789ABCDEF', k=4))
    return f"COMP-{date_str}-{random_hex}"

def format_datetime(value, format_str="%b %d, %Y %I:%M %p"):
    """Formats datetime values for Jinja template presentation."""
    if not value:
        return ""
    return value.strftime(format_str)
