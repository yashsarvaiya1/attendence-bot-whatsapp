# utils/parser.py
import re
from typing import Dict, Any, Optional, Tuple

def parse_attendance_message(message: str) -> Dict[str, Dict[str, Any]]:
    """
    Parse attendance message and return structured data.
    
    Accepts formats like:
    - "kishan - 10 - in, sanat - 9:30 - in, kishan - 16 - out"
    - "Kishan 9 in"
    - "Kishan 09:00 in"
    - "sanat 10:30 out"
    - "Akshay absent"
    - Multiple entries: "Kishan 9 in, Sanat 10:30 out, Akshay absent"
    
    Returns:
    {
        "kishan": {"time": "10:00", "type": "in"},
        "sanat": {"time": "09:30", "type": "in"},
        "akshay": {"status": "absent"}
    }
    """
    if not message or not message.strip():
        return {}
    
    parsed_data = {}
    
    # Split by commas or newlines for multiple entries
    entries = re.split(r'[,\n]+', message.strip())
    
    for entry in entries:
        entry = entry.strip()
        if not entry:
            continue
            
        parsed_entry = parse_single_entry(entry)
        if parsed_entry:
            name, data = parsed_entry
            parsed_data[name] = data
    
    return parsed_data

def parse_single_entry(entry: str) -> Optional[Tuple[str, Dict[str, Any]]]:
    """Parse a single attendance entry"""
    entry = entry.strip().lower()
    
    # Pattern for absent: "name absent" or "name - absent"
    absent_pattern = r'^(\w+)(?:\s*-\s*|\s+)absent$'
    absent_match = re.match(absent_pattern, entry)
    if absent_match:
        name = absent_match.group(1)
        return (name, {"status": "absent"})
    
    # Enhanced pattern for in/out with time and dash separator
    # Matches: "kishan - 10 - in", "kishan 9 in", "kishan - 09:00 - in", "sanat 10:30 out"
    time_pattern = r'^(\w+)(?:\s*-\s*|\s+)(\d{1,2}(?::\d{2})?)(?:\s*-\s*|\s+)(in|out)$'
    time_match = re.match(time_pattern, entry)
    if time_match:
        name = time_match.group(1)
        time_str = time_match.group(2)
        action = time_match.group(3)
        
        # Normalize time format
        normalized_time = normalize_time(time_str)
        if normalized_time:
            return (name, {"time": normalized_time, "type": action})
    
    # If no pattern matches, return None
    return None

def normalize_time(time_str: str) -> Optional[str]:
    """
    Normalize time string to HH:MM format.
    
    Examples:
    - "9" -> "09:00"
    - "09:00" -> "09:00"
    - "10:30" -> "10:30"
    """
    if not time_str:
        return None
    
    time_str = time_str.strip()
    
    # If already in HH:MM format
    if re.match(r'^\d{1,2}:\d{2}$', time_str):
        parts = time_str.split(':')
        hour = int(parts[0])
        minute = int(parts[1])
        
        # Validate time
        if 0 <= hour <= 23 and 0 <= minute <= 59:
            return f"{hour:02d}:{minute:02d}"
    
    # If just hour (e.g., "9" or "09")
    elif re.match(r'^\d{1,2}$', time_str):
        hour = int(time_str)
        
        # Validate hour
        if 0 <= hour <= 23:
            return f"{hour:02d}:00"
    
    return None

def validate_attendance_format(message: str) -> Tuple[bool, str]:
    """
    Validate attendance message format and return validation result.
    
    Returns:
        tuple: (is_valid, error_message)
    """
    if not message or not message.strip():
        return False, "Empty message"
    
    parsed_data = parse_attendance_message(message)
    
    if not parsed_data:
        return False, "No valid attendance entries found. Use format: 'Name Time in/out' or 'Name absent'"
    
    return True, f"Valid format. Found {len(parsed_data)} entries."

# Test function (can be removed in production)
def test_parser():
    """Test the parser with various inputs"""
    test_cases = [
        "kishan - 10 - in, sanat - 9:30 - in, kishan - 16 - out",
        "Kishan 9 in",
        "kishan - 9 - in",  
        "Kishan 09:00 in",
        "sanat 10:30 out",
        "Akshay absent",
        "akshay - absent",
        "Kishan 9 in, Sanat 10:30 out, Akshay absent",
        "kishan 9 in\nsaket 10 out\nrahul absent",
        "kishan - 10 - in, sanat - 9:30 - in",
        "invalid format",
        "",
    ]
    
    print("Testing Parser:")
    print("=" * 50)
    for test in test_cases:
        result = parse_attendance_message(test)
        print(f"Input: '{test}'")
        print(f"Output: {result}")
        print("-" * 30)

if __name__ == "__main__":
    test_parser()
