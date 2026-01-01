"""CSV storage layer for food calorie data."""

import csv
import fcntl
import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from dateutil import parser as date_parser

from .models import FoodEntry


class CSVStorage:
    """Manages food entry data in CSV format."""
    
    CSV_HEADERS = ['id', 'timestamp', 'food_name', 'calories', 'notes']
    
    def __init__(self, file_path: str = 'data/food_entries.csv'):
        """Initialize storage with file path."""
        self.file_path = file_path
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Create CSV file with headers if it doesn't exist or is empty."""
        Path(self.file_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Check if file exists and has content
        needs_header = False
        if not os.path.exists(self.file_path):
            needs_header = True
        elif os.path.getsize(self.file_path) == 0:
            needs_header = True
        
        if needs_header:
            with open(self.file_path, 'w', newline='', encoding='utf-8') as f:
                fcntl.flock(f.fileno(), fcntl.LOCK_EX)
                try:
                    writer = csv.DictWriter(f, fieldnames=self.CSV_HEADERS, quoting=csv.QUOTE_MINIMAL)
                    writer.writeheader()
                finally:
                    fcntl.flock(f.fileno(), fcntl.LOCK_UN)
    
    def _get_next_id(self) -> int:
        """Get next auto-increment ID."""
        entries = self.list_entries()
        if not entries:
            return 1
        return max(entry.id for entry in entries) + 1
    
    def create_entry(self, food_name: str, calories: float, timestamp: str, notes: Optional[str] = None) -> FoodEntry:
        """
        Create a new food entry.
        
        Args:
            food_name: Name of the food
            calories: Calorie value (rounded to 1 decimal)
            timestamp: ISO8601 timestamp
            notes: Optional notes
            
        Returns:
            Created FoodEntry
        """
        entry_id = self._get_next_id()
        entry = FoodEntry(
            id=entry_id,
            timestamp=timestamp,
            food_name=food_name,
            calories=calories,
            notes=notes
        )
        
        with open(self.file_path, 'a', newline='', encoding='utf-8') as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            try:
                writer = csv.DictWriter(f, fieldnames=self.CSV_HEADERS, quoting=csv.QUOTE_MINIMAL)
                writer.writerow({
                    'id': entry.id,
                    'timestamp': entry.timestamp,
                    'food_name': entry.food_name,
                    'calories': entry.calories,
                    'notes': entry.notes or ''
                })
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        
        return entry
    
    def list_entries(self, start_date: Optional[str] = None, end_date: Optional[str] = None,
                    limit: int = 100, offset: int = 0) -> List[FoodEntry]:
        """
        List food entries with optional filtering.
        
        Args:
            start_date: Filter entries from this date
            end_date: Filter entries to this date
            limit: Maximum number of entries to return
            offset: Number of entries to skip
            
        Returns:
            List of FoodEntry objects
        """
        entries = []
        
        with open(self.file_path, 'r', newline='', encoding='utf-8') as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_SH)
            try:
                reader = csv.DictReader(f, quoting=csv.QUOTE_MINIMAL)
                for row in reader:
                    try:
                        # Parse entry
                        entry = FoodEntry(
                            id=int(row['id']),
                            timestamp=row['timestamp'],
                            food_name=row['food_name'],
                            calories=float(row['calories']),
                            notes=row['notes'] if row['notes'] else None
                        )
                        
                        # Apply date filters
                        if start_date or end_date:
                            entry_date = date_parser.isoparse(entry.timestamp)
                            
                            if start_date:
                                start_dt = date_parser.isoparse(start_date)
                                if entry_date < start_dt:
                                    continue
                            
                            if end_date:
                                end_dt = date_parser.isoparse(end_date)
                                if entry_date > end_dt:
                                    continue
                        
                        entries.append(entry)
                    except (ValueError, KeyError):
                        # Skip malformed rows
                        continue
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        
        # Apply pagination
        return entries[offset:offset + limit]
    
    def get_total_count(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> int:
        """Get total count of entries matching filters."""
        # For simplicity, count all matching entries
        all_entries = self.list_entries(start_date=start_date, end_date=end_date, limit=999999)
        return len(all_entries)
    
    def calculate_stats(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> dict:
        """
        Calculate calorie statistics.
        
        Args:
            start_date: Start of date range
            end_date: End of date range
            
        Returns:
            Dictionary with statistics
        """
        entries = self.list_entries(start_date=start_date, end_date=end_date, limit=999999)
        
        if not entries:
            return {
                'total_calories': 0,
                'average_per_day': 0,
                'total_entries': 0,
                'date_range': {
                    'start': start_date or '',
                    'end': end_date or ''
                }
            }
        
        total_calories = sum(entry.calories for entry in entries)
        
        # Calculate date range
        if start_date and end_date:
            start_dt = date_parser.isoparse(start_date)
            end_dt = date_parser.isoparse(end_date)
            days = (end_dt - start_dt).days + 1
        else:
            # Use actual entry dates
            timestamps = [date_parser.isoparse(e.timestamp) for e in entries]
            start_dt = min(timestamps)
            end_dt = max(timestamps)
            days = (end_dt - start_dt).days + 1
            start_date = start_dt.date().isoformat()
            end_date = end_dt.date().isoformat()
        
        average_per_day = total_calories / days if days > 0 else 0
        
        return {
            'total_calories': round(total_calories, 1),
            'average_per_day': round(average_per_day, 2),
            'total_entries': len(entries),
            'date_range': {
                'start': start_date,
                'end': end_date
            }
        }
