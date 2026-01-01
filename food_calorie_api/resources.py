"""Flask RESTful resources for food calorie API."""

import os
from flask import request
from flask_restful import Resource

from .storage import CSVStorage
from .validators import validate_food_entry, validate_query_params


def get_storage():
    """Get storage instance with configurable path."""
    data_file = os.getenv('DATA_FILE', 'data/food_entries.csv')
    return CSVStorage(data_file)


def error_response(message: str, code: str, details: list = None, status: int = 400):
    """Create standardized error response."""
    response = {
        'error': message,
        'code': code
    }
    if details:
        response['details'] = details
    return response, status


class FoodListResource(Resource):
    """Handle GET /api/foods and POST /api/foods."""
    
    def get(self):
        """List food entries with optional filters."""
        storage = get_storage()
        params, errors = validate_query_params(request.args)
        
        if errors:
            return error_response('Validation failed', 'INVALID_INPUT', errors)
        
        try:
            entries = storage.list_entries(
                start_date=params.get('start_date'),
                end_date=params.get('end_date'),
                limit=params['limit'],
                offset=params['offset']
            )
            
            total = storage.get_total_count(
                start_date=params.get('start_date'),
                end_date=params.get('end_date')
            )
            
            return {
                'total': total,
                'entries': [entry.to_dict() for entry in entries]
            }, 200
        except Exception as e:
            return error_response('Storage error', 'STORAGE_ERROR', [{'message': str(e)}], 500)
    
    def post(self):
        """Create a new food entry."""
        storage = get_storage()
        data = request.get_json()
        
        if not data:
            return error_response('Request body required', 'INVALID_INPUT')
        
        validated, errors = validate_food_entry(data)
        
        if errors:
            return error_response('Validation failed', 'INVALID_INPUT', errors)
        
        try:
            entry = storage.create_entry(
                food_name=validated['food_name'],
                calories=validated['calories'],
                timestamp=validated['timestamp'],
                notes=validated.get('notes')
            )
            
            return entry.to_dict(), 201
        except Exception as e:
            return error_response('Storage error', 'STORAGE_ERROR', [{'message': str(e)}], 500)


class FoodStatsResource(Resource):
    """Handle GET /api/foods/stats."""
    
    def get(self):
        """Get calorie statistics."""
        storage = get_storage()
        params = request.args
        errors = []
        
        # Simple date validation
        start_date = params.get('start_date')
        end_date = params.get('end_date')
        
        try:
            stats = storage.calculate_stats(
                start_date=start_date,
                end_date=end_date
            )
            
            return stats, 200
        except Exception as e:
            return error_response('Calculation error', 'INTERNAL_ERROR', [{'message': str(e)}], 500)
