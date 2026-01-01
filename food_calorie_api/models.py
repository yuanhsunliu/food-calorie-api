"""Data models for food calorie tracking."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class FoodEntry:
    """Represents a food calorie entry."""
    
    id: int
    timestamp: str  # ISO8601 UTC format
    food_name: str
    calories: float
    notes: Optional[str] = None
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'timestamp': self.timestamp,
            'food_name': self.food_name,
            'calories': self.calories,
            'notes': self.notes
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create from dictionary."""
        return cls(
            id=data['id'],
            timestamp=data['timestamp'],
            food_name=data['food_name'],
            calories=data['calories'],
            notes=data.get('notes')
        )
