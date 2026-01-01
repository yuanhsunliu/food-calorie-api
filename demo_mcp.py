"""Demo MCP server capabilities without full JSON-RPC."""

import sys
import os
sys.path.insert(0, os.getcwd())

from food_calorie_api.storage import CSVStorage
from food_calorie_api.validators import validate_food_entry

print("╔══════════════════════════════════════════════════════════════╗")
print("║           MCP Server Capability Demo                        ║")
print("╚══════════════════════════════════════════════════════════════╝")
print()

# Initialize storage (same as MCP server uses)
storage = CSVStorage('data/food_entries.csv')

print("🔧 MCP Tools Available:")
print()

# Tool 1: add_food_entry
print("1️⃣  add_food_entry")
print("   Description: Add a new food calorie entry")
print("   Parameters:")
print("     - food_name: string (required)")
print("     - calories: number 0-10000 (required)")
print("     - timestamp: ISO8601 datetime (optional)")
print("     - notes: string max 500 chars (optional)")
print()

# Demo tool 1
print("   ✨ Demo: Adding entry via MCP logic")
validated, errors = validate_food_entry({
    'food_name': 'MCP Demo Banana',
    'calories': 105.5,
    'notes': 'Added via MCP tool simulation'
})

if not errors:
    entry = storage.create_entry(
        food_name=validated['food_name'],
        calories=validated['calories'],
        timestamp=validated['timestamp'],
        notes=validated.get('notes')
    )
    print(f"   ✓ Created entry ID {entry.id}: {entry.food_name} ({entry.calories} cal)")
print()

# Tool 2: list_food_entries
print("2️⃣  list_food_entries")
print("   Description: List food entries with optional filtering")
print("   Parameters:")
print("     - start_date: ISO8601 date (optional)")
print("     - end_date: ISO8601 date (optional)")
print("     - limit: integer 1-1000 (optional, default: 100)")
print()

# Demo tool 2
print("   ✨ Demo: Listing entries")
entries = storage.list_entries(limit=3)
print(f"   ✓ Found {len(entries)} entries (showing 3):")
for e in entries[:3]:
    print(f"     - {e.food_name}: {e.calories} cal")
print()

# Tool 3: get_calorie_stats
print("3️⃣  get_calorie_stats")
print("   Description: Get calorie statistics for date range")
print("   Parameters:")
print("     - start_date: ISO8601 date (optional)")
print("     - end_date: ISO8601 date (optional)")
print()

# Demo tool 3
print("   ✨ Demo: Getting statistics")
stats = storage.calculate_stats()
print(f"   ✓ Statistics:")
print(f"     - Total calories: {stats['total_calories']}")
print(f"     - Average per day: {stats['average_per_day']}")
print(f"     - Total entries: {stats['total_entries']}")
print()

print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
print()

print("📦 MCP Resources Available:")
print()

print("1️⃣  food://entries")
print("   Description: List of all food calorie entries")
print("   MIME Type: application/json")
print()

# Demo resource 1
print("   ✨ Demo: Reading resource")
all_entries = storage.list_entries(limit=1000)
print(f"   ✓ Contains {len(all_entries)} food entries")
print()

print("2️⃣  food://stats")
print("   Description: Overall calorie statistics")
print("   MIME Type: application/json")
print()

# Demo resource 2
print("   ✨ Demo: Reading resource")
stats = storage.calculate_stats()
print(f"   ✓ Current stats: {stats['total_calories']} cal total")
print()

print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
print()

print("🚀 How AI Agents Use This:")
print()
print("1. Agent connects to MCP server via stdio")
print("2. Agent discovers available tools and resources")
print("3. Agent calls tools with JSON parameters:")
print('   {"name": "add_food_entry", "arguments": {"food_name": "Apple", "calories": 95}}')
print("4. Agent receives structured JSON responses")
print("5. Agent can read resources for context")
print()

print("╔══════════════════════════════════════════════════════════════╗")
print("║           ✅ MCP Capabilities Demonstrated!                  ║")
print("╚══════════════════════════════════════════════════════════════╝")

