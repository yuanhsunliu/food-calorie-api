"""BDD-style functional tests for Food Calorie API."""

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from food_calorie_api.app import create_app
from food_calorie_api.storage import CSVStorage


class TestFoodCalorieAPI(unittest.TestCase):
    """Test Food Calorie API endpoints."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary CSV file
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv')
        self.temp_file.close()
        
        # Set environment variable for storage path
        os.environ['DATA_FILE'] = self.temp_file.name
        
        # Create app
        self.app = create_app()
        self.client = self.app.test_client()
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Remove temp file
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_create_food_entry_with_all_fields(self):
        """
        Scenario: Create valid food entry
        WHEN POST request to /api/foods with valid food_name, calories, and timestamp
        THEN system creates entry with auto-generated ID
        AND returns 201 Created with complete entry data
        """
        yesterday = (datetime.utcnow() - timedelta(days=1)).isoformat() + 'Z'
        
        response = self.client.post('/api/foods',
            data=json.dumps({
                'food_name': 'Apple',
                'calories': 95,
                'timestamp': yesterday,
                'notes': 'Morning snack'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['food_name'], 'Apple')
        self.assertEqual(data['calories'], 95.0)
        self.assertEqual(data['notes'], 'Morning snack')
        self.assertIn('id', data)
        self.assertIn('timestamp', data)
    
    def test_create_entry_with_server_timestamp(self):
        """
        Scenario: Create entry with server timestamp
        WHEN POST request without timestamp
        THEN system uses current server time as timestamp
        AND creates entry successfully
        """
        response = self.client.post('/api/foods',
            data=json.dumps({
                'food_name': 'Banana',
                'calories': 105
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('timestamp', data)
    
    def test_reject_negative_calories(self):
        """
        Scenario: Reject invalid calorie value
        WHEN POST request with negative calories value
        THEN system returns 400 Bad Request with structured error response
        """
        response = self.client.post('/api/foods',
            data=json.dumps({
                'food_name': 'Test',
                'calories': -10
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data['code'], 'INVALID_INPUT')
        self.assertIn('details', data)
        self.assertTrue(any(d['field'] == 'calories' for d in data['details']))
    
    def test_reject_future_timestamp(self):
        """
        Scenario: Reject future timestamp
        WHEN POST request with timestamp in the future
        THEN system returns 400 Bad Request with validation error
        """
        future = (datetime.utcnow() + timedelta(days=1)).isoformat() + 'Z'
        
        response = self.client.post('/api/foods',
            data=json.dumps({
                'food_name': 'Test',
                'calories': 100,
                'timestamp': future
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertTrue(any(d['field'] == 'timestamp' for d in data['details']))
    
    def test_reject_missing_required_fields(self):
        """
        Scenario: Reject missing required fields
        WHEN POST request without food_name or calories
        THEN system returns 400 Bad Request with field error details
        """
        response = self.client.post('/api/foods',
            data=json.dumps({
                'calories': 100
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertTrue(any(d['field'] == 'food_name' for d in data['details']))
    
    def test_validate_calories_precision(self):
        """
        Scenario: Validate calories precision
        WHEN calories has more than 1 decimal place
        THEN system rounds to 1 decimal place and accepts request
        """
        response = self.client.post('/api/foods',
            data=json.dumps({
                'food_name': 'Test',
                'calories': 165.789
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['calories'], 165.8)
    
    def test_list_all_entries(self):
        """
        Scenario: List all entries
        WHEN GET request to /api/foods without filters
        THEN system returns paginated list of all food entries
        AND includes total count in response
        """
        # Create test entries
        self.client.post('/api/foods',
            data=json.dumps({'food_name': 'Apple', 'calories': 95}),
            content_type='application/json'
        )
        self.client.post('/api/foods',
            data=json.dumps({'food_name': 'Banana', 'calories': 105}),
            content_type='application/json'
        )
        
        response = self.client.get('/api/foods')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('total', data)
        self.assertIn('entries', data)
        self.assertEqual(data['total'], 2)
        self.assertEqual(len(data['entries']), 2)
    
    def test_paginate_results(self):
        """
        Scenario: Paginate results
        WHEN GET request with limit and offset parameters
        THEN system returns specified number of entries starting from offset
        """
        # Create test entries
        for i in range(5):
            self.client.post('/api/foods',
                data=json.dumps({'food_name': f'Food{i}', 'calories': 100}),
                content_type='application/json'
            )
        
        response = self.client.get('/api/foods?limit=2&offset=1')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['entries']), 2)
        self.assertEqual(data['entries'][0]['food_name'], 'Food1')
    
    def test_calculate_statistics(self):
        """
        Scenario: Calculate statistics for date range
        WHEN GET request to /api/foods/stats
        THEN system returns total_calories, average_per_day, and total_entries
        """
        # Create test entries
        self.client.post('/api/foods',
            data=json.dumps({'food_name': 'Apple', 'calories': 95}),
            content_type='application/json'
        )
        self.client.post('/api/foods',
            data=json.dumps({'food_name': 'Banana', 'calories': 105}),
            content_type='application/json'
        )
        
        response = self.client.get('/api/foods/stats')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('total_calories', data)
        self.assertIn('average_per_day', data)
        self.assertIn('total_entries', data)
        self.assertEqual(data['total_entries'], 2)
        self.assertEqual(data['total_calories'], 200.0)


class TestCSVStorage(unittest.TestCase):
    """Test CSV storage operations."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv')
        self.temp_file.close()
        self.storage = CSVStorage(self.temp_file.name)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_persist_new_entry(self):
        """
        Scenario: Persist new entry
        WHEN food entry is created via API
        THEN system appends entry to CSV file with all fields
        AND assigns unique auto-incrementing ID
        """
        entry = self.storage.create_entry(
            food_name='Apple',
            calories=95.0,
            timestamp='2026-01-01T10:00:00Z',
            notes='Test'
        )
        
        self.assertEqual(entry.id, 1)
        self.assertEqual(entry.food_name, 'Apple')
        
        # Verify in CSV
        entries = self.storage.list_entries()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].id, 1)
    
    def test_handle_special_characters(self):
        """
        Scenario: Handle special characters in CSV
        WHEN entry contains comma or quotes
        THEN CSV module handles escaping automatically
        """
        entry = self.storage.create_entry(
            food_name='Apple, Red Delicious',
            calories=95.0,
            timestamp='2026-01-01T10:00:00Z',
            notes='Fresh from "market"'
        )
        
        # Read back and verify
        entries = self.storage.list_entries()
        self.assertEqual(entries[0].food_name, 'Apple, Red Delicious')
        self.assertEqual(entries[0].notes, 'Fresh from "market"')


if __name__ == '__main__':
    unittest.main()
