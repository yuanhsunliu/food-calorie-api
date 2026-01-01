"""Input validation for API requests."""

from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from dateutil import parser as date_parser


class ValidationError(Exception):
    """Validation error with field details."""
    
    def __init__(self, details: List[Dict[str, str]]):
        self.details = details
        super().__init__("Validation failed")


def validate_food_entry(data: Dict[str, Any]) -> Tuple[Dict[str, Any], Optional[List[Dict[str, str]]]]:
    """
    Validate food entry data.
    
    Returns:
        Tuple of (validated_data, errors)
    """
    errors = []
    validated = {}
    
    # Validate food_name
    food_name = data.get('food_name', '').strip()
    if not food_name:
        errors.append({'field': 'food_name', 'message': 'Required field'})
    elif len(food_name) > 200:
        errors.append({'field': 'food_name', 'message': 'Maximum 200 characters'})
    else:
        validated['food_name'] = food_name
    
    # Validate calories
    try:
        calories = float(data.get('calories', 0))
        if calories < 0:
            errors.append({'field': 'calories', 'message': 'Must be >= 0'})
        elif calories > 10000:
            errors.append({'field': 'calories', 'message': 'Must be <= 10000'})
        else:
            # Round to 1 decimal place
            validated['calories'] = round(calories, 1)
    except (TypeError, ValueError):
        errors.append({'field': 'calories', 'message': 'Must be a valid number'})
    
    # Validate timestamp (optional)
    timestamp = data.get('timestamp')
    if timestamp:
        try:
            dt = date_parser.isoparse(timestamp)
            # Check if future
            if dt > datetime.now(dt.tzinfo):
                errors.append({'field': 'timestamp', 'message': 'Cannot be in the future'})
            else:
                # Convert to UTC ISO8601
                validated['timestamp'] = dt.isoformat()
        except (ValueError, TypeError):
            errors.append({'field': 'timestamp', 'message': 'Must be ISO8601 UTC format'})
    else:
        # Use server time
        validated['timestamp'] = datetime.utcnow().isoformat() + 'Z'
    
    # Validate notes (optional)
    notes = data.get('notes')
    if notes:
        if len(notes) > 500:
            errors.append({'field': 'notes', 'message': 'Maximum 500 characters'})
        else:
            validated['notes'] = notes
    
    return validated, errors if errors else None


def validate_date_format(date_str: str, field_name: str) -> Optional[Dict[str, str]]:
    """
    Validate date string format.
    
    Returns:
        Error dict if invalid, None if valid
    """
    try:
        date_parser.isoparse(date_str)
        return None
    except (ValueError, TypeError):
        return {'field': field_name, 'message': 'Must be ISO8601 date format'}


def validate_query_params(params: Dict[str, Any]) -> Tuple[Dict[str, Any], Optional[List[Dict[str, str]]]]:
    """
    Validate query parameters for listing entries.
    
    Returns:
        Tuple of (validated_params, errors)
    """
    errors = []
    validated = {}
    
    # Validate start_date
    if 'start_date' in params:
        error = validate_date_format(params['start_date'], 'start_date')
        if error:
            errors.append(error)
        else:
            validated['start_date'] = params['start_date']
    
    # Validate end_date
    if 'end_date' in params:
        error = validate_date_format(params['end_date'], 'end_date')
        if error:
            errors.append(error)
        else:
            validated['end_date'] = params['end_date']
    
    # Validate limit
    if 'limit' in params:
        try:
            limit = int(params['limit'])
            if limit < 1:
                errors.append({'field': 'limit', 'message': 'Must be >= 1'})
            else:
                validated['limit'] = min(limit, 1000)
        except (TypeError, ValueError):
            errors.append({'field': 'limit', 'message': 'Must be a valid integer'})
    else:
        validated['limit'] = 100
    
    # Validate offset
    if 'offset' in params:
        try:
            offset = int(params['offset'])
            if offset < 0:
                errors.append({'field': 'offset', 'message': 'Must be >= 0'})
            else:
                validated['offset'] = offset
        except (TypeError, ValueError):
            errors.append({'field': 'offset', 'message': 'Must be a valid integer'})
    else:
        validated['offset'] = 0
    
    return validated, errors if errors else None
