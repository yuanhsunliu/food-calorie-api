#!/bin/bash

BASE_URL="http://localhost:5001"
echo "========================================="
echo "Final Integration Test"
echo "========================================="
echo

# Test 1: Add multiple food entries
echo "Test 1: Adding multiple food entries..."
for food in "Oatmeal:150" "Banana:105" "Chicken Salad:320" "Apple:95" "Yogurt:120"; do
  name=$(echo $food | cut -d: -f1)
  cal=$(echo $food | cut -d: -f2)
  curl -s -X POST "$BASE_URL/api/foods" \
    -H "Content-Type: application/json" \
    -d "{\"food_name\": \"$name\", \"calories\": $cal}" > /dev/null
  echo "  ✓ Added $name ($cal cal)"
done
echo

# Test 2: List all entries
echo "Test 2: List all entries"
RESULT=$(curl -s "$BASE_URL/api/foods")
TOTAL=$(echo $RESULT | python3 -c "import sys, json; print(json.load(sys.stdin)['total'])")
echo "  Total entries: $TOTAL"
echo

# Test 3: Get statistics
echo "Test 3: Get calorie statistics"
curl -s "$BASE_URL/api/foods/stats" | python3 -m json.tool
echo

# Test 4: Test pagination
echo "Test 4: Test pagination (limit=2)"
curl -s "$BASE_URL/api/foods?limit=2" | python3 -c "
import sys, json
data = json.load(sys.stdin)
print(f'  Returned {len(data[\"entries\"])} entries (total: {data[\"total\"]})')
for e in data['entries']:
    print(f'  - {e[\"food_name\"]}: {e[\"calories\"]} cal')
"
echo

# Test 5: Test error handling
echo "Test 5: Test error handling (negative calories)"
curl -s -X POST "$BASE_URL/api/foods" \
  -H "Content-Type: application/json" \
  -d '{"food_name": "Test", "calories": -10}' | python3 -c "
import sys, json
data = json.load(sys.stdin)
print(f'  Error code: {data[\"code\"]}')
print(f'  Error message: {data[\"error\"]}')
"
echo

echo "========================================="
echo "✅ All integration tests completed!"
echo "========================================="
