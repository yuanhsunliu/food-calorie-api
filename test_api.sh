#!/bin/bash

BASE_URL="http://localhost:5001"

echo "========================================="
echo "Testing Food Calorie API"
echo "========================================="
echo

# Test 1: Create food entry with all fields
echo "Test 1: POST /api/foods - Create entry with all fields"
curl -s -X POST "$BASE_URL/api/foods" \
  -H "Content-Type: application/json" \
  -d '{
    "food_name": "Apple",
    "calories": 95,
    "timestamp": "2026-01-01T08:30:00Z",
    "notes": "Morning snack"
  }' | python3 -m json.tool
echo
echo

# Test 2: Create entry without timestamp (server generates)
echo "Test 2: POST /api/foods - Create entry without timestamp"
curl -s -X POST "$BASE_URL/api/foods" \
  -H "Content-Type: application/json" \
  -d '{
    "food_name": "Chicken Breast",
    "calories": 165.5
  }' | python3 -m json.tool
echo
echo

# Test 3: Create entry with decimal rounding
echo "Test 3: POST /api/foods - Decimal rounding (165.789 -> 165.8)"
curl -s -X POST "$BASE_URL/api/foods" \
  -H "Content-Type: application/json" \
  -d '{
    "food_name": "Banana",
    "calories": 105.789
  }' | python3 -m json.tool
echo
echo

# Test 4: Create entry with special characters in name
echo "Test 4: POST /api/foods - Special characters (comma, quotes)"
curl -s -X POST "$BASE_URL/api/foods" \
  -H "Content-Type: application/json" \
  -d '{
    "food_name": "Apple, Red Delicious",
    "calories": 95.5,
    "notes": "Fresh from \"market\""
  }' | python3 -m json.tool
echo
echo

# Test 5: Validation error - negative calories
echo "Test 5: POST /api/foods - Validation error (negative calories)"
curl -s -X POST "$BASE_URL/api/foods" \
  -H "Content-Type: application/json" \
  -d '{
    "food_name": "Test",
    "calories": -10
  }' | python3 -m json.tool
echo
echo

# Test 6: Validation error - future timestamp
echo "Test 6: POST /api/foods - Validation error (future timestamp)"
curl -s -X POST "$BASE_URL/api/foods" \
  -H "Content-Type: application/json" \
  -d '{
    "food_name": "Test",
    "calories": 100,
    "timestamp": "2030-01-01T10:00:00Z"
  }' | python3 -m json.tool
echo
echo

# Test 7: Validation error - missing required field
echo "Test 7: POST /api/foods - Validation error (missing food_name)"
curl -s -X POST "$BASE_URL/api/foods" \
  -H "Content-Type: application/json" \
  -d '{
    "calories": 100
  }' | python3 -m json.tool
echo
echo

# Test 8: List all entries
echo "Test 8: GET /api/foods - List all entries"
curl -s "$BASE_URL/api/foods" | python3 -m json.tool
echo
echo

# Test 9: List with limit
echo "Test 9: GET /api/foods?limit=2 - Pagination"
curl -s "$BASE_URL/api/foods?limit=2" | python3 -m json.tool
echo
echo

# Test 10: Get statistics
echo "Test 10: GET /api/foods/stats - Calorie statistics"
curl -s "$BASE_URL/api/foods/stats" | python3 -m json.tool
echo
echo

echo "========================================="
echo "All tests completed!"
echo "========================================="
