import re

def validate_phone(phone_str: str) -> bool:
    """
    Validate that a phone number matches the international E.164 format.
    Example: +14155238886 or +919876543210
    """
    if not phone_str:
        return False
    # E.164 format: leading '+' followed by 10 to 15 digits
    pattern = re.compile(r"^\+[1-9]\d{9,14}$")
    return bool(pattern.match(phone_str))

def validate_json_payload(data: dict, required_fields: list) -> tuple[bool, str]:
    """
    Validate that all required fields are present in the JSON request payload.
    Returns (True, "") if valid, otherwise (False, "Error message").
    """
    if not data:
        return False, "Request payload is missing or not valid JSON"
        
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"
        
    return True, ""
